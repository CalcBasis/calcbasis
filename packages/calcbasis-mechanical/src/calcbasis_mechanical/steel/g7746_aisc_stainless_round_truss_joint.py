"""mechanical/G-7746 — round stainless steel tube truss joint, AISC 370-25 section K2.2."""

from __future__ import annotations

from math import exp, pi, sin

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


CALC_ID = "mechanical/G-7746"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    outer, wall, fy = v["chord_diameter"], v["chord_thickness"], v["chord_yield_strength"]
    branch, thin, kind = v["branch_diameter"], v["branch_thickness"], v["joint"]
    ratio, second = branch / outer, v["tension_branch_diameter"]
    overlap = kind == "K_overlap"
    if kind in ("K_gap", "K_overlap") and (
        second is None or v["tension_branch_thickness"] is None or v["tension_branch_angle"] is None or v["gap"] is None
    ):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a K-joint needs the second branch and the gap. No result is returned.",
            hint="Enter tension_branch_diameter, tension_branch_thickness, tension_branch_angle and gap (negative for an overlap).",
        )

    def limit(ok, text):
        if not ok:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: {text}. No result is returned.",
                hint="The joint is outside Table K2.1a. Change the sizes, or use a detailed analysis.",
            )

    both = [(branch, thin)] + ([(second, v["tension_branch_thickness"])] if kind.startswith("K") else [])
    limit(outer / wall <= (40.0 if kind == "cross" else 50.0), f"the chord has D/t = {outer / wall:.0f}")
    for size, part in both:
        limit(size / part <= 50.0, f"a branch has D_b/t_b = {size / part:.0f}, above 50")
        least = size / outer >= 0.4 if kind == "K_gap" else size / outer > 0.2
        limit(least and size <= outer, f"the width ratio is {size / outer:.2f}")
    if v["branch_force"] == "compression" or kind.startswith("K"):
        most = 0.05 * MODULUS[v["alloy_family"]] / v["branch_yield_strength"]
        limit(branch / thin <= most, f"the compression branch has D_b/t_b = {branch / thin:.0f}, above {most:.0f}")
    angle = v["branch_angle"] * pi / 180.0
    use = v["chord_stress_ratio"]
    if use > 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the chord is used to more than 100 %. No result is returned.",
            hint="Use a stronger chord.",
        )
    chord = 1.0 if v["chord_face"] == "tension" else 1.0 - 0.3 * use * (1.0 + use)
    slim, out = outer / (2.0 * wall), {}
    if kind.startswith("K"):
        gap = v["gap"]
        if overlap:
            limit(gap < 0.0, "an overlapped joint has a negative gap")
            over, under = (branch, thin), (second, v["tension_branch_thickness"])
            lean, name = v["branch_angle"], "compression"
            if v["overlapping_branch"] == "tension":
                over, under, lean, name = under, over, v["tension_branch_angle"], "tension"
            share = -gap / (over[0] / sin(lean * pi / 180.0)) * 100.0
            limit(25.0 <= share <= 100.0, f"the overlap of the {name} branch is {share:.0f} %, outside 25 to 100 %")
            limit(over[1] <= under[1], "the overlapping branch is thicker than the other one")
            out["overlap"] = share
        else:
            limit(gap >= thin + v["tension_branch_thickness"], "the gap is below the sum of the two branch thicknesses")
        lean_2 = v["tension_branch_angle"] * pi / 180.0
        reach = branch / (2.0 * sin(angle)) + second / (2.0 * sin(lean_2)) + gap
        offset = reach * sin(angle) * sin(lean_2) / sin(angle + lean_2) - outer / 2.0
        out["eccentricity"] = offset
        limit(-0.55 <= offset / outer <= 0.25, f"the eccentricity is {offset / outer:.2f} D, outside -0.55 to 0.25")
        gap_factor = slim**0.2 * (1.0 + 0.024 * slim**1.2 / (exp(0.5 * gap / wall - 1.33) + 1.0))
        out["gap_factor"] = gap_factor
        across = fy * wall**2 * (2.0 + 11.33 * ratio) * gap_factor * chord / 1e3
    elif kind == "cross":
        across = fy * wall**2 * 5.7 / (1.0 - 0.81 * ratio) * chord / 1e3
    else:
        across = fy * wall**2 * (3.1 + 15.6 * ratio**2) * slim**0.2 * chord / 1e3
    keep = 1.0
    if v["chord_end_distance"] is not None and v["chord_end_distance"] < outer * (1.25 - ratio / 2.0):
        keep = 0.5
        ctx.warn("near_chord_end", "The joint is close to an open end of the chord. The strength is reduced by 50 %.")

    def strengths(size, lean):
        found = [(across / sin(lean), 0.90, 1.67)]
        if not overlap and size < outer - 2.0 * wall:
            punching = 0.6 * fy * wall * pi * size * (1.0 + sin(lean)) / (2.0 * sin(lean) ** 2) / 1e3
            found.append((punching, 0.95, 1.58))
        return keep * min(n * f for n, f, _ in found), keep * min(n / w for n, _, w in found), found

    first = strengths(branch, angle)
    out |= {
        "design_strength": first[0],
        "allowable_strength": first[1],
        "chord_strength": first[2][0][0],
        "chord_factor": chord,
        "width_ratio": ratio,
        "chord_slenderness": slim,
    }
    if len(first[2]) > 1:
        out["punching_strength"] = first[2][1][0]
    if kind.startswith("K"):
        out["tension_design_strength"], out["tension_allowable_strength"], _ = strengths(
            second, v["tension_branch_angle"] * pi / 180.0
        )
    if v["force"] is not None:
        out["use"] = v["force"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored branch force is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Round stainless steel tube truss joint: T, Y, cross and K (AISC 370-25)",
        version="1.0.0",
        summary="Strength of a welded joint of round stainless steel tubes in a truss: T-, Y-, cross- and K-joints with a gap or an overlap, with the stress in the chord and the limits of the method, ANSI/AISC 370-25 section K2.2.",
        keywords=(
            "AISC 370",
            "stainless steel connection",
            "不锈钢连接 美标",
            "stainless HSS truss connection",
            "stainless round tube joint",
            "stainless CHS K joint",
            "stainless tubular joint strength",
            "AISC 370 chapter K",
            "chord plastification stainless",
            "stainless T Y X joint",
            "不锈钢管桁架 节点",
            "不锈钢圆管 相贯节点",
            "不锈钢 K形节点",
        ),
        inputs=(
            Param(
                "alloy_family",
                "Family of the stainless steel. It sets the modulus of elasticity: 193,000 MPa for austenitic and 200,000 MPa for duplex steel.",
                kind="choice",
                choices=("austenitic", "duplex"),
            ),
            Param(
                "joint",
                "T_or_Y: one branch. cross: branches on opposite sides. K_gap, K_overlap: a compression and a tension branch on the same side.",
                kind="choice",
                choices=("T_or_Y", "cross", "K_gap", "K_overlap"),
            ),
            Param("chord_diameter", "Outside diameter of the chord.", unit="mm", symbol="D", **_POS),
            Param(
                "chord_thickness",
                "Design wall thickness of the chord. Use the design thickness: 0.95 times the nominal one for hollow sections and for parts up to 5 mm, unless the product standard keeps the tolerance within 5 %.",
                unit="mm",
                symbol="t",
                **_POS,
            ),
            Param(
                "chord_yield_strength", "Specified minimum yield stress of the chord.", unit="MPa", symbol="F_y", **_POS
            ),
            Param(
                "branch_diameter",
                "Outside diameter of the branch. For K-joints of the compression branch.",
                unit="mm",
                symbol="D_b",
                **_POS,
            ),
            Param("branch_thickness", "Design wall thickness of this branch.", unit="mm", symbol="t_b", **_POS),
            Param(
                "branch_yield_strength",
                "Specified minimum yield stress of this branch.",
                unit="MPa",
                symbol="F_yb",
                **_POS,
            ),
            Param(
                "branch_angle",
                "Acute angle between this branch and the chord.",
                unit="deg",
                symbol="θ",
                hard_min=30.0,
                hard_max=90.0,
                default=90.0,
                default_reason="T-joint.",
            ),
            Param(
                "branch_force",
                "T, Y and cross: force in the branch.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="Has the stricter limits.",
            ),
            Param(
                "tension_branch_diameter",
                "K-joint: outside diameter of the tension branch.",
                unit="mm",
                symbol="D_b2",
                required=False,
                **_POS,
            ),
            Param(
                "tension_branch_thickness",
                "K-joint: design wall thickness of the tension branch.",
                unit="mm",
                symbol="t_b2",
                required=False,
                **_POS,
            ),
            Param(
                "tension_branch_angle",
                "K-joint: angle between the tension branch and the chord.",
                unit="deg",
                symbol="θ_2",
                required=False,
                hard_min=30.0,
                hard_max=90.0,
            ),
            Param(
                "gap",
                "K-joint: gap between the toes of the branches on the chord. Negative for an overlap.",
                unit="mm",
                symbol="g",
                required=False,
            ),
            Param(
                "overlapping_branch",
                "K_overlap: the branch that is cut to fit over the other one.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="Common detail.",
            ),
            Param(
                "chord_stress_ratio",
                "Use of the chord by its axial force and moment: |P/(F_c·A) + M/(F_c·S)|, with F_c = F_y (LRFD) or 0.60·F_y (ASD). For round chords on the side of the joint with the lower compression.",
                unit="1",
                symbol="U_c",
                hard_min=0.0,
                default=0.0,
                default_reason="No stress in the chord.",
            ),
            Param(
                "chord_face",
                "Stress in the wall of the chord where the branches are welded.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="Safe.",
            ),
            Param(
                "chord_end_distance",
                "Distance from the branch to an open end of the chord. Leave out if it is far away.",
                unit="mm",
                symbol="l_end",
                required=False,
                **_POS,
            ),
            Param(
                "force",
                "Factored force in the branch, for K-joints in the compression branch (LRFD).",
                unit="kN",
                symbol="P_u",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("design_strength", "Design branch force, LRFD.", "kN", "φ·P_n"),
            Output("allowable_strength", "Allowable branch force, ASD.", "kN", "P_n/Ω"),
            Output("use", "Branch force over design strength.", "1", "U"),
            Output("tension_design_strength", "K-joint: design force of the tension branch, LRFD.", "kN", "φ·P_n2"),
            Output(
                "tension_allowable_strength", "K-joint: allowable force of the tension branch, ASD.", "kN", "P_n2/Ω"
            ),
            Output("chord_strength", "Nominal branch force for plastification of the chord.", "kN", "P_c"),
            Output("punching_strength", "Nominal branch force for punching of the chord wall.", "kN", "P_v"),
            Output("chord_factor", "Factor for the stress in the chord.", "1", "Q_f"),
            Output("gap_factor", "Factor for the gap.", "1", "Q_g"),
            Output("eccentricity", "Eccentricity of the member axes. Positive away from the branches.", "mm", "e"),
            Output("overlap", "Overlap in per cent.", "1", "O_v"),
            Output("width_ratio", "Diameter ratio.", "1", "β", intermediate=True),
            Output("chord_slenderness", "Half of the diameter over the thickness.", "1", "γ", intermediate=True),
        ),
        formulas=(
            "β = D_b/D, γ = D/(2·t)",
            "T, Y: P_c·sin θ = F_y·t²·(3.1 + 15.6·β²)·γ^0.2·Q_f",
            "cross: P_c·sin θ = F_y·t²·5.7/(1 − 0.81·β)·Q_f",
            "K: P_c·sin θ = F_y·t²·(2.0 + 11.33·β)·Q_g·Q_f, the same for the tension branch",
            "Q_g = γ^0.2·(1 + 0.024·γ^1.2/(exp(0.5·g/t − 1.33) + 1))",
            "Q_f = 1 − 0.3·U_c·(1 + U_c) (compression), 1 (tension)",
            "D_b < D − 2·t: P_v = 0.6·F_y·t·π·D_b·(1 + sin θ)/(2·sin² θ)",
            "φ, Ω = 0.90, 1.67 (P_c); 0.95, 1.58 (P_v); P_n governs with the lower value",
            "l_end < D·(1.25 − β/2): 50 % of the strength",
            "a = D_b/(2·sin θ) + D_b2/(2·sin θ_2) + g",
            "e = a·sin θ·sin θ_2/sin(θ + θ_2) − D/2",
            "O_v = −100·g·sin θ_i/D_bi of the overlapping branch i",
        ),
        assumptions=(
            "The axes of all members lie in one plane.",
            "The forces of the two K branches balance each other across the chord within 20 %.",
        ),
        limitations=(
            "Joints outside the limits of Table K2.1a are refused.",
            "The welds and the branches need their own checks.",
            "Some cross-joints deform by more than 1 % of the chord diameter at service load.",
            "Mixed joint actions need an interpolation between the joint types.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections K2.1, K2.2, K2.4 and K2.5, equations K2-2 and K2-4 to K2-10, Tables K2.1 and K2.1a",
                note="Round tube truss joints and their limits. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Eccentricity and overlap from the geometry of the joint.",
            ),
        ),
        related=(
            "mechanical/G-7747",
            "mechanical/G-7732",
            "mechanical/G-7405",
            "mechanical/G-7741",
        ),
        formula=_formula,
    )
)
