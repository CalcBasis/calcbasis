"""mechanical/G-6405 — axial capacity of a branch at an unstiffened rectangular hollow section joint,
GB 50017-2017 clause 13.4.2 items 1, 2 and 5 (T, Y and X joints, gapped K and N joints)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2302_gb_axial_stability import COEFFICIENTS, stability_factor
from .g6204_gb_gusset_slenderness_limits import epsilon_k

CALC_ID = "mechanical/G-6405"
BETA_LOW = 0.85
MODES = ("chord_face", "chord_side_wall", "interpolated", "chord_shear", "effective_width", "punching_shear")

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="13.4.1 (table 13.4.1), 13.4.2 items 1, 2 and 5, expressions (13.4.2-1) to (13.4.2-23)",
    note="T, Y and X joints with β ≤ 0.85: N_ui = 1.8(h_i/(b·C·sinθ_i) + 2)·t²f/(C·sinθ_i)·ψ_n, C = (1 − β)^0.5, "
    "ψ_n = 1.0 − 0.25σ/(β·f) with the chord in compression (σ the larger chord compressive stress) and 1.0 in "
    "tension. β = 1.0: N_ui = (2h_i/sinθ_i + 10t)·t·f_k/sinθ_i·ψ_n; X joints with θ_i < 90° and h ≥ h_i/cosθ_i "
    "also N_ui = 2h·t·f_v/sinθ_i; f_k = f for a tension branch, 0.8φf (T, Y) or (0.65 sinθ_i)φf (X) for a "
    "compression branch, φ from λ = 1.73(h/t − 2)·(1/sinθ_i)^0.5. 0.85 < β < 1.0: linear in β between the two, "
    "and not above N_ui = 2.0(h_i − 2t_i + b_ei)t_i·f_i, b_ei = 10/(b/t)·t·f_y/(t_i·f_yi)·b_i ≤ b_i; for "
    "0.85 ≤ β ≤ 1 − 2t/b also not above 2.0(h_i/sinθ_i + b'_ei)·t·f_v/sinθ_i, b'_ei = 10/(b/t)·b_i ≤ b_i. "
    "Gapped K and N joints: the least of 8/sinθ_i·β·(b/(2t))^0.5·t²f·ψ_n, A_v·f_v/sinθ_i, 2.0(h_i − 2t_i + "
    "(b_i + b_ei)/2)t_i·f_i and, for β ≤ 1 − 2t/b, 2.0(h_i/sinθ_i + (b_i + b'_ei)/2)·t·f_v/sinθ_i; A_v = "
    "(2h + αb)t, α = (3t²/(3t² + 4a²))^0.5 (0 for circular branches); chord in the gap N = (A − α_v·A_v)f, "
    "α_v = 1 − (1 − (V/V_p)²)^0.5, V_p = A_v·f_v. Circular branches: D_i for b_i and h_i and the result times "
    "π/4. β = b_1/b (T, Y, X), (b_1 + b_2 + h_1 + h_2)/(4b) (K, N), D_1/b or (D_1 + D_2)/b for circular "
    "branches. Range of table 13.4.1: b_i/b ≥ 0.25 (T, Y, X), ≥ 0.1 + 0.01b/t and β ≥ 0.35 (gapped K, N); "
    "b_i/t_i and h_i/t_i ≤ 37ε_k,i and ≤ 35 in compression, ≤ 35 in tension; 0.5 ≤ h_i/b_i ≤ 2.0; b/t and h/t "
    "≤ 35; 0.5(1 − β) ≤ a/b ≤ 1.5(1 − β) and a ≥ t_1 + t_2; circular branches 0.4 ≤ D_i/b ≤ 0.8, D_i/t_i ≤ "
    "44ε_k,i in compression and ≤ 50 in tension. Method cited; text not reproduced. Formula images checked "
    "against a public online copy of GB 50017-2017 on 2026-12-21.",
)


def _warn_range(v, ctx, beta, k_joint):
    b, h, t = v["chord_width"], v["chord_height"], v["chord_thickness"]
    bi, ti = v["brace_width"], v["brace_thickness"]
    hi = bi if v["brace_shape"] == "circular" else v["brace_height"]
    eps = epsilon_k(v["brace_yield_strength"])
    compression = v["brace_force_sense"] == "compression"
    issues = []
    if v["brace_shape"] == "circular":
        if not 0.4 <= bi / b <= 0.8:
            issues.append(f"D_i/b = {bi / b:.2f} is outside 0.4 to 0.8")
        lim = 44.0 * eps if compression else 50.0
        if bi / ti > lim:
            issues.append(f"D_i/t_i = {bi / ti:.1f} exceeds {lim:.1f}")
    else:
        low = 0.1 + 0.01 * b / t if k_joint else 0.25
        if bi / b < low:
            issues.append(f"b_i/b = {bi / b:.3f} is below {low:.3f}")
        lim = min(37.0 * eps, 35.0) if compression else 35.0
        if max(bi, hi) / ti > lim:
            issues.append(f"b_i/t_i or h_i/t_i = {max(bi, hi) / ti:.1f} exceeds {lim:.1f}")
        if not 0.5 <= hi / bi <= 2.0:
            issues.append(f"h_i/b_i = {hi / bi:.2f} is outside 0.5 to 2.0")
    if max(b, h) / t > 35.0:
        issues.append(f"b/t or h/t = {max(b, h) / t:.1f} exceeds 35")
    if k_joint:
        if beta < 0.35:
            issues.append(f"β = {beta:.3f} is below 0.35")
        a = v["gap"]
        if a < v["brace_thickness"] + v["other_brace_thickness"]:
            issues.append("the gap a is less than t_1 + t_2")
        if a / b < 0.5 * (1.0 - beta):
            issues.append(f"a/b = {a / b:.3f} is below 0.5(1 − β) = {0.5 * (1.0 - beta):.3f}")
    for msg in issues:
        ctx.warn("outside_table_13_4_1", f"{msg} (table 13.4.1).")


def _formula(v, ctx):
    b, h, t = v["chord_width"], v["chord_height"], v["chord_thickness"]
    f, fv, fy = v["chord_design_strength"], v["chord_shear_strength"], v["chord_yield_strength"]
    fi, fyi, ti = v["brace_design_strength"], v["brace_yield_strength"], v["brace_thickness"]
    circular = v["brace_shape"] == "circular"
    bi = v["brace_width"]
    hi = bi if circular else v["brace_height"]
    if not circular and hi is None:
        raise CalcError("missing_input", "A rectangular branch needs its height h_i.", hint="Enter brace_height.")
    theta = math.radians(v["brace_angle"])
    s = math.sin(theta)
    joint = v["joint"]
    k_joint = joint == "k_gap"
    if bi > b:
        raise CalcError(
            "invalid_value",
            "The branch is wider than the chord.",
            hint="Check brace_width and chord_width: the branch sits on the chord face.",
        )
    out = {}
    if k_joint:
        if v["gap"] is None or v["other_brace_thickness"] is None:
            raise CalcError(
                "missing_input",
                "A gapped K or N joint needs the gap a and the wall thickness of the other branch.",
                hint="Enter gap and other_brace_thickness.",
            )
        b2 = v["other_brace_width"] if v["other_brace_width"] is not None else bi
        if circular:
            beta = (bi + b2) / b
        else:
            h2 = v["other_brace_height"] if v["other_brace_height"] is not None else hi
            beta = (bi + hi + b2 + h2) / (4.0 * b)
        a = v["gap"]
        if a / b > 1.5 * (1.0 - beta):
            raise CalcError(
                "out_of_scope",
                f"a/b = {a / b:.3f} exceeds 1.5(1 − β) = {1.5 * (1.0 - beta):.3f}: table 13.4.1 note 1 checks each "
                "branch as a T or Y joint.",
                hint="Use joint t_y for each branch.",
            )
    else:
        beta = bi / b
    out["width_ratio"] = beta
    _warn_range(v, ctx, beta, k_joint)
    sigma = v["chord_compressive_stress"]
    psi = 1.0 - 0.25 * sigma / (beta * f)
    if psi <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"ψ_n = {psi:.3f}: the chord compressive stress leaves no capacity by (13.4.2-3).",
            hint="Check the chord compressive stress σ.",
        )
    out["chord_stress_factor"] = psi
    b_e = min(bi, 10.0 / (b / t) * t * fy / (ti * fyi) * bi)
    b_ep = min(bi, 10.0 / (b / t) * bi)
    punch_applies = beta <= 1.0 - 2.0 * t / b
    candidates = {}
    if k_joint:
        alpha = 0.0 if circular else math.sqrt(3.0 * t**2 / (3.0 * t**2 + 4.0 * v["gap"] ** 2))
        av = (2.0 * h + alpha * b) * t
        out["shear_area"] = av
        candidates["chord_face"] = 8.0 / s * beta * math.sqrt(b / (2.0 * t)) * t**2 * f * psi
        candidates["chord_shear"] = av * fv / s
        candidates["effective_width"] = 2.0 * (hi - 2.0 * ti + (bi + b_e) / 2.0) * ti * fi
        if punch_applies:
            candidates["punching_shear"] = 2.0 * (hi / s + (bi + b_ep) / 2.0) * t * fv / s
        if v["gap_shear"] is not None:
            vp = av * fv
            ratio = v["gap_shear"] * 1e3 / vp
            if ratio > 1.0:
                ctx.warn("gap_shear_exceeds", f"V/V_p = {ratio:.2f}: the chord shear in the gap exceeds A_v·f_v.")
            else:
                alpha_v = 1.0 - math.sqrt(1.0 - ratio**2)
                out["gap_shear_factor"] = alpha_v
                if v["chord_area"] is not None:
                    out["chord_gap_capacity"] = (v["chord_area"] - alpha_v * av) * f / 1e3
    else:

        def face(bt: float) -> float:
            c = math.sqrt(1.0 - bt)
            p = 1.0 - 0.25 * sigma / (bt * f)
            return 1.8 * (hi / (b * c * s) + 2.0) * t**2 * f / (c * s) * p

        def wall() -> float:
            if v["brace_force_sense"] == "tension":
                fk = f
            else:
                if v["section_class"] is None:
                    raise CalcError(
                        "missing_input",
                        "A compression branch with β above 0.85 needs the section class for φ of (13.4.2-8, -9).",
                        hint="Enter section_class (a, b, c or d) for the chord side wall.",
                    )
                lam = 1.73 * (h / t - 2.0) * math.sqrt(1.0 / s)
                phi = stability_factor(lam / math.pi * math.sqrt(fy / v["elastic_modulus"]), v["section_class"])
                out["side_wall_slenderness"] = lam
                out["stability_factor"] = phi
                fk = 0.8 * phi * f if joint == "t_y" else 0.65 * s * phi * f
            out["side_wall_strength"] = fk
            n = (2.0 * hi / s + 10.0 * t) * t * fk / s * psi
            if joint == "x" and v["brace_angle"] < 90.0 and h >= hi / math.cos(theta):
                n = min(n, 2.0 * h * t * fv / s)
            return n

        if beta <= BETA_LOW:
            candidates["chord_face"] = face(beta)
        else:
            n_low, n_high = face(BETA_LOW), wall()
            if beta >= 1.0:
                candidates["chord_side_wall"] = n_high
            else:
                candidates["interpolated"] = n_low + (n_high - n_low) * (beta - BETA_LOW) / (1.0 - BETA_LOW)
        if beta >= BETA_LOW:
            candidates["effective_width"] = 2.0 * (hi - 2.0 * ti + b_e) * ti * fi
            if punch_applies:
                candidates["punching_shear"] = 2.0 * (hi / s + b_ep) * t * fv / s
    factor = math.pi / 4.0 if circular else 1.0
    caps = {k: val * factor / 1e3 for k, val in candidates.items()}
    mode = min(caps, key=caps.get)
    out["capacity"] = caps[mode]
    out["governing_mode"] = MODES.index(mode) + 1
    for k, val in caps.items():
        out[f"{k}_capacity"] = val
    out["effective_width"] = b_e
    if v["brace_force"] is not None:
        out["utilization"] = v["brace_force"] / out["capacity"]
        if out["utilization"] > 1.0:
            ctx.warn("joint_fails", f"The branch force is at {out['utilization']:.2f} of the joint capacity.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rectangular hollow section joints: branch axial capacity, T, Y, X and gapped K joints (GB 50017)",
        version="1.0.0",
        summary=(
            "Axial capacity of a rectangular or circular branch welded without stiffeners to a rectangular hollow "
            "section chord by GB 50017-2017 13.4.2: chord face plastification for β ≤ 0.85, chord side wall "
            "buckling or shear for β = 1.0 with linear interpolation between, the effective width and punching "
            "shear limits, and for gapped K and N joints the chord face, chord shear in the gap, effective width "
            "and punching shear, with the axial capacity of the chord in the gap. The range of table 13.4.1 is "
            "checked."
        ),
        keywords=(
            "rectangular hollow section joint capacity",
            "RHS truss joint chord face plastification",
            "square tube K joint gap",
            "矩形管节点承载力",
            "方钢管 直接焊接节点 支管承载力",
            "矩形钢管 K形间隙节点",
            "方管桁架节点 主管表面塑性",
        ),
        inputs=(
            Param(
                "joint",
                "Joint type: T or Y (t_y), X (x) or gapped K or N (k_gap).",
                kind="choice",
                choices=("t_y", "x", "k_gap"),
            ),
            Param("chord_width", "Chord width b (the face the branch is welded to).", unit="mm", symbol="b", **_POS),
            Param("chord_height", "Chord height h (in the plane of the joint).", unit="mm", symbol="h", **_POS),
            Param("chord_thickness", "Chord wall thickness.", unit="mm", symbol="t", **_POS),
            Param("chord_design_strength", "Design strength f of the chord.", unit="MPa", symbol="f", **_POS),
            Param("chord_shear_strength", "Shear design strength f_v of the chord.", unit="MPa", symbol="f_v", **_POS),
            Param("chord_yield_strength", "Yield strength f_y of the chord.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "brace_shape",
                "Branch section: rectangular or circular (D_i for b_i and h_i, result times π/4).",
                kind="choice",
                choices=("rectangular", "circular"),
                default="rectangular",
                default_reason="the main case of 13.4.2",
            ),
            Param(
                "brace_width",
                "Branch width b_i across the chord face, or outside diameter D_i of a circular branch.",
                unit="mm",
                symbol="b_i",
                **_POS,
            ),
            Param(
                "brace_height",
                "Branch height h_i along the chord (rectangular branches).",
                unit="mm",
                symbol="h_i",
                required=False,
                **_POS,
            ),
            Param("brace_thickness", "Branch wall thickness.", unit="mm", symbol="t_i", **_POS),
            Param("brace_design_strength", "Design strength f_i of the branch.", unit="MPa", symbol="f_i", **_POS),
            Param("brace_yield_strength", "Yield strength f_yi of the branch.", unit="MPa", symbol="f_yi", **_POS),
            Param(
                "brace_angle",
                "Angle θ_i between branch and chord axes.",
                unit="deg",
                symbol="θ_i",
                hard_min=30.0,
                hard_max=90.0,
            ),
            Param(
                "brace_force_sense",
                "Branch in tension or compression (sets f_k and the limits of table 13.4.1).",
                kind="choice",
                choices=("compression", "tension"),
            ),
            Param(
                "chord_compressive_stress",
                "Larger absolute axial compressive stress in the chord on either side of the joint; 0 when the chord "
                "is in tension.",
                unit="MPa",
                symbol="σ",
                default=0.0,
                default_reason="ψ_n = 1.0, as for a chord in tension",
                hard_min=0.0,
            ),
            Param(
                "section_class",
                "Section class for φ of the chord side wall (β above 0.85, compression branch); the clause does not "
                "name one.",
                kind="choice",
                choices=tuple(COEFFICIENTS),
                required=False,
            ),
            Param(
                "gap",
                "Gap a between the two branches on the chord face (K and N joints).",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "other_brace_width",
                "Width b_2 (or diameter D_2) of the other branch of a K or N joint; defaults to b_i.",
                unit="mm",
                symbol="b_2",
                required=False,
                **_POS,
            ),
            Param(
                "other_brace_height",
                "Height h_2 of the other branch; defaults to h_i.",
                unit="mm",
                symbol="h_2",
                required=False,
                **_POS,
            ),
            Param(
                "other_brace_thickness",
                "Wall thickness t_2 of the other branch of a K or N joint.",
                unit="mm",
                symbol="t_2",
                required=False,
                **_POS,
            ),
            Param(
                "gap_shear",
                "Chord shear V in the gap of a K or N joint (the vertical component of either branch force).",
                unit="kN",
                symbol="V",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "chord_area",
                "Chord cross-section area A, for the gap axial capacity.",
                unit="mm**2",
                symbol="A",
                required=False,
                **_POS,
            ),
            Param(
                "brace_force",
                "Design axial force in the branch.",
                unit="kN",
                symbol="N_i",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of steel.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="the value of GB 50017 table 4.4.8",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("capacity", "Branch axial capacity N_ui at the joint, the least of the modes.", "kN", "N_ui"),
            Output(
                "governing_mode",
                "1 chord face, 2 chord side wall, 3 interpolated, 4 chord shear, 5 effective width, 6 punching shear.",
                "1",
            ),
            Output("utilization", "N_i/N_ui.", "1"),
            Output("chord_gap_capacity", "Axial capacity of the chord in the gap, (A − α_v·A_v)f.", "kN", "N_gap"),
            Output("width_ratio", "β.", "1", "β", intermediate=True),
            Output("chord_stress_factor", "ψ_n.", "1", "ψ_n", intermediate=True),
            Output("chord_face_capacity", "(13.4.2-1) or (13.4.2-15).", "kN", "N_face", intermediate=True),
            Output(
                "chord_side_wall_capacity",
                "(13.4.2-5), with (13.4.2-6) for X joints.",
                "kN",
                "N_wall",
                intermediate=True,
            ),
            Output("interpolated_capacity", "Linear in β between β = 0.85 and 1.0.", "kN", "N_int", intermediate=True),
            Output("chord_shear_capacity", "A_v·f_v/sinθ_i (13.4.2-16).", "kN", "N_shear", intermediate=True),
            Output("effective_width_capacity", "(13.4.2-11) or (13.4.2-17).", "kN", "N_eff", intermediate=True),
            Output("punching_shear_capacity", "(13.4.2-13) or (13.4.2-18).", "kN", "N_pun", intermediate=True),
            Output("effective_width", "b_ei (13.4.2-12).", "mm", "b_ei", intermediate=True),
            Output("side_wall_strength", "f_k (13.4.2-7 to -9).", "MPa", "f_k", intermediate=True),
            Output("side_wall_slenderness", "λ (13.4.2-10).", "1", "λ", intermediate=True),
            Output("stability_factor", "φ of the chord side wall.", "1", "φ", intermediate=True),
            Output("shear_area", "A_v = (2h + αb)t (13.4.2-19).", "mm**2", "A_v", intermediate=True),
            Output("gap_shear_factor", "α_v (13.4.2-22).", "1", "α_v", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "β ≤ 0.85: N_ui = 1.8(h_i/(b·C·sinθ_i) + 2)·t²f/(C·sinθ_i)·ψ_n,   C = (1 − β)^0.5",
            "ψ_n = 1.0 − 0.25σ/(β·f) (chord compressed),   1.0 (chord in tension)",
            "β = 1.0: N_ui = (2h_i/sinθ_i + 10t)·t·f_k/sinθ_i·ψ_n;   X: also 2h·t·f_v/sinθ_i",
            "f_k = f (tension),   0.8φf (T, Y),   (0.65 sinθ_i)φf (X);   λ = 1.73(h/t − 2)√(1/sinθ_i)",
            "N_ui = 2.0(h_i − 2t_i + b_ei)t_i·f_i,   b_ei = 10/(b/t)·t·f_y/(t_i·f_yi)·b_i ≤ b_i",
            "N_ui = 2.0(h_i/sinθ_i + b'_ei)·t·f_v/sinθ_i,   b'_ei = 10/(b/t)·b_i ≤ b_i",
            "K gap: N_ui = 8/sinθ_i·β·(b/(2t))^0.5·t²f·ψ_n,   A_v·f_v/sinθ_i",
            "K gap: N_ui = 2.0(h_i − 2t_i + (b_i + b_ei)/2)t_i·f_i",
            "K gap: N_ui = 2.0(h_i/sinθ_i + (b_i + b'_ei)/2)·t·f_v/sinθ_i   (β ≤ 1 − 2t/b)",
            "A_v = (2h + αb)t,   α = √(3t²/(3t² + 4a²))",
            "N = (A − α_v·A_v)f,   α_v = 1 − √(1 − (V/V_p)²),   V_p = A_v·f_v",
        ),
        assumptions=(
            "Between β = 0.85 and 1.0 the β ≤ 0.85 expression is evaluated at β = 0.85 and the β = 1.0 expression "
            "as given, and the capacity is interpolated linearly in β.",
            "The effective width limit (13.4.2-11) is applied for 0.85 ≤ β ≤ 1.0, as the commentary to 13.4.2 says "
            "for all joints with β ≥ 0.85; item 1 3) names it for 0.85 < β < 1.0.",
            "For X joints with θ_i < 90° and h ≥ h_i/cosθ_i the smaller of (13.4.2-5) and (13.4.2-6) is taken.",
            "The section class for φ of the chord side wall is not named in 13.4.2 and is entered by the user.",
            "For circular branches every N_ui expression uses D_i for b_i and h_i and is multiplied by π/4 (item 5).",
        ),
        limitations=(
            "Overlapped K and N joints (item 3), KT joints (item 4), branch moments (13.4.3), locally reinforced "
            "joints (13.4.4) and the welds (13.4.5) are not covered.",
            "Gapped K and N joints with a/b > 1.5(1 − β) are rejected: note 1 of table 13.4.1 checks them as T or "
            "Y joints.",
            "The detailing rules of 13.2 are checked by G-6406.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6406", "mechanical/G-6401", "mechanical/G-2302"),
        formula=_formula,
    )
)
