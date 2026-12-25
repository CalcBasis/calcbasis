"""mechanical/R-2603 — Torsion with shear and bending of a rectangular beam (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._aci import (
    FC,
    FY,
    FY_TIE,
    GRADE_60,
    INCH,
    PSI,
    SCOPE_CODES,
    SHEAR,
    aci318,
    check_depth,
    check_range,
    root_stress,
    tie_yield,
)

CALC_ID = "mechanical/R-2603"


def _formula(v, ctx):
    f, d, h, b, cover = v["concrete_strength"], v["effective_depth"], v["height"], v["width"], v["stirrup_cover"]
    check_range("aci318_95", f, v["yield_strength"], CALC_ID)
    check_depth(d, h, CALC_ID)
    if 2.0 * cover >= min(b, h):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: stirrup_cover leaves no room for the stirrups.",
            hint="Distance from the face of the beam to the centre line of the stirrups, in mm.",
        )
    root, fyl = root_stress(f), min(v["yield_strength"], GRADE_60)
    fyv = tie_yield(v["tie_strength"])
    outer, around = b * h, 2.0 * (b + h)
    inner = (b - 2.0 * cover) * (h - 2.0 * cover)
    line = 2.0 * (b + h - 4.0 * cover)
    torque, force = v["torsion"] * 1e6, v["shear_force"] * 1000.0
    start = SHEAR * root * outer**2 / around
    result = {"free_torsion": start / 1e6}
    if v["kind"] == "compatibility" and torque > 4.0 * start:
        torque = 4.0 * start
    small = torque < start
    shear_stress = force / (b * d)
    twist = 0.0 if small else torque * line / (1.7 * inner**2)
    together = math.hypot(shear_stress, twist)
    limit = SHEAR * 10.0 * root
    if together > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small", "Shear and torsion together are too high for this section (11.6.3.1). Make it larger."
        )
    cot = 1.0 / math.tan(math.radians(v["strut_angle"]))
    concrete = 2.0 * root * b * d
    shear_steel = max(force / SHEAR - concrete, 0.0) / (fyv * d)
    leg = 0.0 if small else torque / SHEAR / (2.0 * 0.85 * inner * fyv * cot)
    legs = shear_steel + 2.0 * leg
    least = 50.0 * PSI * b / fyv
    if not small or force > SHEAR * concrete / 2.0:
        legs = max(legs, least)
    result |= {
        "design_torsion": torque / 1e6,
        "utilization": 100.0 * together / limit,
        "shear_stress": shear_stress,
        "torsion_stress": twist,
        "stirrup_leg": 1000.0 * leg,
        "stirrups_together": 1000.0 * legs,
    }
    if small:
        ctx.warn("torsion_ignored", "The torsion is small enough to be left out (11.6.1).")
        result["long_steel"] = 0.0
    else:
        long = leg * line * fyv / fyl * cot**2
        smallest = max(5.0 * root * outer / fyl - max(leg, 25.0 * PSI * b / fyv) * line * fyv / fyl, 0.0)
        relief = min(v["moment"] * 1e6 / (0.9 * d * fyl), long)
        spacing = min(line / 8.0, 12.0 * INCH)
        result |= {
            "long_steel": max(long, smallest),
            "least_long_steel": smallest,
            "long_steel_relief": relief,
            "largest_spacing": spacing,
        }
        if v["stirrup_spacing"] is not None:
            result["least_bar"] = max(v["stirrup_spacing"] / 24.0, 0.375 * INCH)
            if v["stirrup_spacing"] > spacing * (1.0 + 1e-9):
                ctx.warn("spacing_too_large", f"The spacing is above {spacing:.4g} mm (11.6.6.1).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Torsion with shear and bending of a rectangular beam (ACI 318-95)",
        version="1.0.0",
        summary="Stirrups and long bars that a solid rectangular beam needs for torsion together with shear, by the space truss of ACI 318-95, 11.6, with the check of the size of the section and the least steel.",
        keywords=(
            "torsion",
            "space truss",
            "thin-walled tube",
            "closed stirrups",
            "longitudinal torsion steel",
            "shear and torsion",
            "compatibility torsion",
            "ACI 318",
            "受扭",
            "空间桁架",
            "剪扭",
            "抗扭纵筋",
            "美标受扭",
            "协调扭转",
        ),
        inputs=(
            positive(
                "torsion",
                "Factored torsion. Sections closer to the support than d may take the value at d.",
                "kN*m",
                "T_u",
            ),
            not_negative("shear_force", "Factored shear force at the same section.", "kN", "V_u"),
            zero(
                "moment",
                "Factored bending moment, for the relief of the long bars in the compressed part.",
                "kN*m",
                "M_u",
                "no relief",
            ),
            Param(
                "kind",
                "equilibrium: the beam must carry this torsion. compatibility: it may shrink when the beam cracks and other parts take over (11.6.2.2).",
                kind="choice",
                choices=("equilibrium", "compatibility"),
            ),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Effective depth.", "mm", "d"),
            positive(
                "stirrup_cover", "From the face of the beam to the centre line of the closed stirrups.", "mm", "c_t"
            ),
            FC,
            FY,
            FY_TIE,
            Param(
                "strut_angle",
                "Angle of the concrete struts.",
                unit="deg",
                symbol="θ",
                default=45.0,
                default_reason="11.6.3.6 for reinforced concrete",
                hard_min=30.0,
                hard_max=60.0,
            ),
            positive(
                "stirrup_spacing",
                "Spacing of the stirrups, to check it and to find the smallest bar.",
                "mm",
                "s",
                False,
            ),
        ),
        outputs=(
            Output("utilization", "Stress from shear and torsion over its limit.", "percent", "η"),
            Output("stirrup_leg", "One leg of closed stirrup for the torsion, per metre.", "mm**2/m", "a_t"),
            Output(
                "stirrups_together",
                "Two legs for torsion and shear together, with the least steel, per metre.",
                "mm**2/m",
                "a_vt",
            ),
            Output(
                "long_steel",
                "Long bars for the torsion, spread around the stirrups, in addition to the bending steel.",
                "mm**2",
                "A_l",
            ),
            Output("least_long_steel", "Least long steel.", "mm**2", "A_lm"),
            Output(
                "long_steel_relief", "Steel that may be left out in the part pressed by the moment.", "mm**2", "A_c"
            ),
            Output("largest_spacing", "Largest spacing of the stirrups.", "mm", "s_max"),
            Output("least_bar", "Smallest diameter of the long bars. Only with stirrup_spacing.", "mm", "d_b"),
            Output("design_torsion", "Torsion used in the design.", "kN*m", "T_d"),
            Output("free_torsion", "Torsion that may be left out.", "kN*m", "T_0"),
            Output("shear_stress", "Stress from the shear force.", "MPa", "v_u"),
            Output("torsion_stress", "Stress from the torsion.", "MPa", "v_t"),
        ),
        formulas=(
            "T_0 = 0.85·√f_ck·(b·h)²/[2·(b + h)], in psi",
            "T_d = T_u, at most 4·T_0 for compatibility",
            "A_h = (b − 2·c_t)·(h − 2·c_t), p_h = 2·(b + h − 4·c_t)",
            "v_u = V_u/(b·d), v_t = T_d·p_h/(1.7·A_h²)",
            "√(v_u² + v_t²) ≤ 0.85·(2·√f_ck + 8·√f_ck)",
            "a_t = T_d/(0.85·2·0.85·A_h·f_yv·cot θ)",
            "a_vt = (V_u/0.85 − 2·√f_ck·b·d)/(f_yv·d) + 2·a_t ≥ 50·b/f_yv, in psi",
            "A_l = a_t·p_h·f_yv/f_yk·cot² θ ≥ A_lm",
            "A_lm = 5·√f_ck·b·h/f_yk − a_t·p_h·f_yv/f_yk, with a_t ≥ 25·b/f_yv, in psi",
            "A_c = M_u/(0.9·d·f_yk)",
            "s_max = p_h/8 ≤ 12 in, d_b = s/24 ≥ 3/8 in",
        ),
        assumptions=(
            "The cracked beam works as a tube with a truss of stirrups, long bars and concrete struts.",
            "The concrete part of the shear strength stays 2·√f_ck, also with torsion.",
            "Both steels count up to 60000 psi (11.6.3.4).",
        ),
        limitations=(
            SCOPE_CODES,
            "For solid rectangles of normal weight concrete without prestress. Boxes and flanges are not covered.",
            "The torsion steel comes on top of the bending steel. Place the long bars at most 12 in apart, one in each corner.",
            "Extend the torsion steel at least b_t + d beyond the point where it is no longer needed (11.6.6.3).",
        ),
        sources=(
            aci318("11.6.1", "Torsion that may be left out."),
            aci318("11.6.2.2", "Compatibility torsion."),
            aci318("11.6.3", "Size of the section and steel."),
            aci318("11.6.5", "Least steel."),
            aci318("11.6.6", "Spacing."),
        ),
        related=(
            "mechanical/R-2602",
            "mechanical/R-2202",
            "mechanical/R-2505",
            "mechanical/R-2703",
        ),
        formula=_formula,
    )
)
