"""mechanical/G-7747 — square stainless steel tube K-joint, AISC 370-25 section K2.3."""

from __future__ import annotations

from math import pi, sin, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


CALC_ID = "mechanical/G-7747"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    wide, wall, fy, gap = v["chord_width"], v["chord_thickness"], v["chord_yield_strength"], v["gap"]
    b_c, t_c, f_c, a_c = (
        v["branch_width"],
        v["branch_thickness"],
        v["branch_yield_strength"],
        v["branch_angle"] * pi / 180.0,
    )
    b_t, t_t, f_t, a_t = (
        v["tension_branch_width"],
        v["tension_branch_thickness"],
        v["tension_branch_yield_strength"] or f_c,
        v["tension_branch_angle"] * pi / 180.0,
    )
    modulus = MODULUS[v["alloy_family"]]

    def limit(ok, text):
        if not ok:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: {text}. No result is returned.",
                hint="The joint is outside Table K2.2a. Change the sizes, or use a detailed analysis.",
            )

    reach = b_c / (2.0 * sin(a_c)) + b_t / (2.0 * sin(a_t)) + gap
    offset = reach * sin(a_c) * sin(a_t) / sin(a_c + a_t) - wide / 2.0
    limit(-0.55 <= offset / wide <= 0.25, f"the eccentricity is {offset / wide:.2f} B, outside -0.55 to 0.25")
    limit(b_t / t_t <= 35.0, f"the tension branch has B_b/t_b = {b_t / t_t:.0f}, above 35")
    use = v["chord_stress_ratio"]
    if use > 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the chord is used to more than 100 %. No result is returned.",
            hint="Use a stronger chord.",
        )
    ratio, slim = (b_c + b_t) / (2.0 * wide), wide / (2.0 * wall)
    out = {"eccentricity": offset, "width_ratio": ratio, "chord_slenderness": slim}
    if gap > 0.0:
        limit(wide / wall <= 35.0, f"the chord has B/t = {wide / wall:.0f}, above 35")
        most = min(1.25 * sqrt(modulus / f_c), 35.0)
        limit(b_c / t_c <= most, f"the compression branch has B_b/t_b = {b_c / t_c:.0f}, above {most:.0f}")
        limit(
            min(b_c, b_t) / wide >= max(0.1 + slim / 50.0, 0.35),
            f"a branch is too narrow, B_b/B = {min(b_c, b_t) / wide:.2f}",
        )
        limit(max(b_c, b_t) <= wide, "a branch is wider than the chord")
        limit(min(b_c, b_t) >= 0.63 * max(b_c, b_t), "the widths of the branches differ too much")
        limit(gap >= t_c + t_t, "the gap is below the sum of the two branch thicknesses")
        limit(
            0.5 * (1.0 - ratio) <= gap / wide <= 1.5 * (1.0 - ratio),
            f"the gap ratio g/B is {gap / wide:.2f}, outside {0.5 * (1 - ratio):.2f} to {1.5 * (1 - ratio):.2f}",
        )
        chord = 1.0 if v["chord_face"] == "tension" else min(max(1.3 - 0.4 * use / ratio, 0.4), 1.0)
        across = fy * wall**2 * 9.8 * ratio * sqrt(slim) * chord / 1e3
        first, second, phi, omega = across / sin(a_c), across / sin(a_t), 0.90, 1.67
        out["chord_factor"] = chord
    else:
        limit(wide / wall <= 30.0, f"the chord has B/t = {wide / wall:.0f}, above 30")
        most = 1.1 * sqrt(modulus / f_c)
        limit(b_c / t_c <= most, f"the compression branch has B_b/t_b = {b_c / t_c:.0f}, above {most:.0f}")
        limit(min(b_c, b_t) / wide >= 0.25 and max(b_c, b_t) <= wide, "a branch width is outside 0.25 B to B")
        comp = (b_c, t_c, f_c, a_c)
        pull = (b_t, t_t, f_t, a_t)
        over, under = (comp, pull) if v["overlapping_branch"] == "compression" else (pull, comp)
        b, t, f, lean = over
        share = -gap / (b / sin(lean)) * 100.0
        limit(25.0 <= share <= 100.0, f"the overlap is {share:.0f} %, outside 25 to 100 %")
        limit(b / under[0] >= 0.75, "the overlapping branch is below 0.75 of the width of the other one")
        limit(t <= under[1], "the overlapping branch is thicker than the other one")
        on_chord = min(10.0 / (wide / wall) * fy * wall / (f * t) * b, b)
        on_branch = min(10.0 / (under[0] / under[1]) * under[2] * under[1] / (f * t) * b, b)
        sides = 2.0 * b - 4.0 * t
        if share < 50.0:
            length = share / 50.0 * sides + on_chord + on_branch
        elif share < 80.0:
            length = sides + on_chord + on_branch
        else:
            length = sides + b + on_branch
        upper = f * t * length / 1e3
        areas = [4.0 * t * (b - t), 4.0 * under[1] * (under[0] - under[1])]
        if v["branch_area"] is not None and v["tension_branch_area"] is not None:
            areas = [v["branch_area"] * 1e2, v["tension_branch_area"] * 1e2]
            if v["overlapping_branch"] == "tension":
                areas.reverse()
        lower = upper * under[2] * areas[1] / (f * areas[0])
        first, second = (upper, lower) if v["overlapping_branch"] == "compression" else (lower, upper)
        phi, omega = 0.95, 1.58
        out |= {"overlap": share, "chord_effective_width": on_chord, "branch_effective_width": on_branch}
    if v["chord_end_distance"] is not None and v["chord_end_distance"] < wide * (1.25 - ratio / 2.0):
        first, second = 0.5 * first, 0.5 * second
        ctx.warn("near_chord_end", "The joint is close to an open end of the chord. The strength is reduced by 50 %.")
    out |= {
        "design_strength": phi * first,
        "allowable_strength": first / omega,
        "nominal_strength": first,
        "tension_design_strength": phi * second,
        "tension_allowable_strength": second / omega,
    }
    if v["force"] is not None:
        out["use"] = v["force"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored branch force is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Square stainless steel tube truss K-joint, gap or overlap (AISC 370-25)",
        version="1.0.0",
        summary="Strength of a welded K- or N-joint of square stainless steel tubes in a truss, with a gap or an overlap, the stress in the chord and the limits of the method, ANSI/AISC 370-25 section K2.3.",
        keywords=(
            "AISC 370",
            "stainless steel connection",
            "不锈钢连接 美标",
            "stainless square HSS K connection",
            "stainless SHS truss joint",
            "stainless gapped K joint",
            "stainless overlapped K joint",
            "AISC 370 chapter K square",
            "stainless N joint",
            "不锈钢方管桁架 节点",
            "不锈钢方管 K形节点",
            "不锈钢 搭接节点",
        ),
        inputs=(
            Param(
                "alloy_family",
                "Family of the stainless steel. It sets the modulus of elasticity: 193,000 MPa for austenitic and 200,000 MPa for duplex steel.",
                kind="choice",
                choices=("austenitic", "duplex"),
            ),
            Param("chord_width", "Outside width of the square chord.", unit="mm", symbol="B", **_POS),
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
            Param("branch_width", "Outside width of the compression branch.", unit="mm", symbol="B_b1", **_POS),
            Param(
                "branch_thickness", "Design wall thickness of the compression branch.", unit="mm", symbol="t_b1", **_POS
            ),
            Param(
                "branch_yield_strength",
                "Specified minimum yield stress of the compression branch.",
                unit="MPa",
                symbol="F_yb1",
                **_POS,
            ),
            Param(
                "branch_angle",
                "Angle between the compression branch and the chord.",
                unit="deg",
                symbol="θ_1",
                hard_min=30.0,
                hard_max=90.0,
            ),
            Param("tension_branch_width", "Outside width of the tension branch.", unit="mm", symbol="B_b2", **_POS),
            Param(
                "tension_branch_thickness",
                "Design wall thickness of the tension branch.",
                unit="mm",
                symbol="t_b2",
                **_POS,
            ),
            Param(
                "tension_branch_yield_strength",
                "Specified minimum yield stress of the tension branch, if it is different.",
                unit="MPa",
                symbol="F_yb2",
                required=False,
                **_POS,
            ),
            Param(
                "tension_branch_angle",
                "Angle between the tension branch and the chord.",
                unit="deg",
                symbol="θ_2",
                hard_min=30.0,
                hard_max=90.0,
            ),
            Param(
                "gap",
                "Gap between the toes of the branches on the chord. Negative for an overlap.",
                unit="mm",
                symbol="g",
            ),
            Param(
                "overlapping_branch",
                "Overlap: the branch that is cut to fit over the other one.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="Common detail.",
            ),
            Param(
                "branch_area",
                "Overlap: area of the compression branch. Leave out both areas to use 4·t·(B − t).",
                unit="cm^2",
                symbol="A_b1",
                required=False,
                **_POS,
            ),
            Param(
                "tension_branch_area",
                "Overlap: area of the tension branch.",
                unit="cm^2",
                symbol="A_b2",
                required=False,
                **_POS,
            ),
            Param(
                "chord_stress_ratio",
                "Use of the chord by its axial force and moment: |P/(F_c·A) + M/(F_c·S)|, with F_c = F_y (LRFD) or 0.60·F_y (ASD). For square chords on the side of the joint with the higher compression.",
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
                "Distance from the branches to an open end of the chord. Leave out if it is far away.",
                unit="mm",
                symbol="l_end",
                required=False,
                **_POS,
            ),
            Param(
                "force",
                "Factored force in the compression branch (LRFD).",
                unit="kN",
                symbol="P_u",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("design_strength", "Design force of the compression branch, LRFD.", "kN", "φ·P_n"),
            Output("allowable_strength", "Allowable force of the compression branch, ASD.", "kN", "P_n/Ω"),
            Output("use", "Branch force over design strength.", "1", "U"),
            Output("tension_design_strength", "Design force of the tension branch, LRFD.", "kN", "φ·P_n2"),
            Output("tension_allowable_strength", "Allowable force of the tension branch, ASD.", "kN", "P_n2/Ω"),
            Output("nominal_strength", "Nominal force of the compression branch.", "kN", "P_n"),
            Output("eccentricity", "Eccentricity of the member axes. Positive away from the branches.", "mm", "e"),
            Output("chord_factor", "Gap: factor for the stress in the chord.", "1", "Q_f"),
            Output("overlap", "Overlap in per cent.", "1", "O_v"),
            Output(
                "chord_effective_width",
                "Overlap: effective width of the branch on the chord.",
                "mm",
                "B_eoi",
                intermediate=True,
            ),
            Output(
                "branch_effective_width",
                "Overlap: effective width of the branch on the other branch.",
                "mm",
                "B_eov",
                intermediate=True,
            ),
            Output("width_ratio", "Effective width ratio.", "1", "β_eff", intermediate=True),
            Output("chord_slenderness", "Half of the width over the thickness.", "1", "γ", intermediate=True),
        ),
        formulas=(
            "β_eff = (B_b1 + B_b2)/(2·B), γ = B/(2·t)",
            "gap: P_n·sin θ = F_y·t²·9.8·β_eff·γ^0.5·Q_f, φ = 0.90, Ω = 1.67",
            "Q_f = 1.3 − 0.4·U_c/β_eff, from 0.4 to 1.0 (compression); 1 (tension)",
            "overlap, i: overlapping, j: other branch, φ = 0.95, Ω = 1.58",
            "O_v < 50: P_ni = F_yi·t_i·(O_v/50·(2·B_i − 4·t_i) + B_eoi + B_eov)",
            "50 ≤ O_v < 80: P_ni = F_yi·t_i·(2·B_i − 4·t_i + B_eoi + B_eov)",
            "O_v ≥ 80: P_ni = F_yi·t_i·(2·B_i − 4·t_i + B_i + B_eov)",
            "B_eoi = 10/(B/t)·F_y·t/(F_yi·t_i)·B_i ≤ B_i",
            "B_eov = 10/(B_j/t_j)·F_yj·t_j/(F_yi·t_i)·B_i ≤ B_i",
            "P_nj = P_ni·F_yj·A_j/(F_yi·A_i)",
            "a = B_b1/(2·sin θ_1) + B_b2/(2·sin θ_2) + g",
            "e = a·sin θ_1·sin θ_2/sin(θ_1 + θ_2) − B/2",
            "O_v = −100·g·sin θ_i/B_i",
        ),
        assumptions=(
            "The axes of all members lie in one plane, and the tube walls are parallel to it.",
            "The forces of the two branches balance each other across the chord within 20 %.",
            "The reduction near an open chord end uses the distance of Table K2.1a with β_eff.",
        ),
        limitations=(
            "T-, Y- and cross-joints of square tubes are not in chapter K. Check them by the limit states of chapter J.",
            "The shear of the chord in the gap, punching and the branch ends of gapped joints need the checks of chapter J.",
            "Joints outside the limits of Table K2.2a are refused.",
            "The welds and the members need their own checks.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections K2.1, K2.3 to K2.5, equations K2-3, K2-4 and K2-11 to K2-18, Tables K2.2 and K2.2a",
                note="Square tube K-joints and their limits. Method cited; text not reproduced. Read on 2026-12-25.",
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
            "mechanical/G-7746",
            "mechanical/G-7732",
            "mechanical/G-7405",
            "mechanical/G-7741",
        ),
        formula=_formula,
    )
)
