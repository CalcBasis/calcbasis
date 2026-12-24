"""mechanical/R-2808 — Beam of a special moment frame (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive, zero
from ._aci import (
    BENDING,
    FC,
    FY,
    FY_TIE,
    INCH,
    PSI,
    SCOPE_CODES,
    SHEAR,
    aci318,
    check_depth,
    check_range,
    rectangular_moment,
    root_stress,
    special_materials,
    tie_yield,
)

CALC_ID = "mechanical/R-2808"


def _formula(v, ctx):
    f, fy, b, h, d = v["concrete_strength"], v["yield_strength"], v["width"], v["height"], v["effective_depth"]
    check_range("aci318_95", f, None, CALC_ID)
    check_depth(d, h, CALC_ID)
    span = v["clear_span"] * 1000.0
    axial = v["axial_force"] * 1000.0
    if axial > b * h * f / 10.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above A_g·f'c/10, so the member counts as a column.",
            hint="Use R-4604 (21.4.1).",
        )
    special_materials(ctx, f, fy)
    top, bottom = v["top_steel"], v["bottom_steel"]
    least = max(3.0 * math.sqrt(f / PSI), 200.0) * PSI * b * d / fy
    most = 0.025 * b * d
    if not (least * (1.0 - 1e-9) <= min(top, bottom) and max(top, bottom) <= most * (1.0 + 1e-9)):
        ctx.warn("steel_limits", "Top and bottom bars must each be between A_min and 2.5 % of b·d (21.3.2.1).")
    if span < 4.0 * d * (1.0 - 1e-9) or b < 0.3 * h * (1.0 - 1e-9) or b < 10.0 * INCH * (1.0 - 1e-3):
        ctx.warn(
            "size_limits", "The beam needs a clear span of 4·d, a width of 0.3·h and a width of 10 in, 254 mm (21.3.1)."
        )
    if v["column_width"] is not None and b > (v["column_width"] + 1.5 * h) * (1.0 + 1e-9):
        ctx.warn("too_wide", "The beam is wider than the column plus 0.75·h on each side (21.3.1.4).")
    hogging = rectangular_moment(top, fy, b, d, f)
    sagging = rectangular_moment(bottom, fy, b, d, f)
    if sagging < 0.5 * hogging * (1.0 - 1e-9):
        ctx.warn(
            "bottom_bars",
            "The bottom bars at the column must give at least half of the strength of the top bars (21.3.2.2).",
        )
    first = rectangular_moment(top, 1.25 * fy, b, d, f)
    second = rectangular_moment(bottom, 1.25 * fy, b, d, f)
    sway = (first + second) / span
    force = sway + v["load"] * span / 2.0
    root = root_stress(f)
    no_concrete = sway >= 0.5 * force * (1.0 - 1e-9) and axial < b * h * f / 20.0
    concrete = 0.0 if no_concrete else 2.0 * root * b * d
    grip, spacing = tie_yield(v["tie_strength"]), v["hoop_spacing"]
    hoops = v["hoop_area"] * grip * d / spacing
    if hoops > 8.0 * root * b * d * (1.0 + 1e-9):
        hoops = 8.0 * root * b * d
        ctx.warn("hoops_capped", "The hoops are stronger than 8·√f'c·b·d. Only this part counts (11.5.6.8).")
    strength = SHEAR * (concrete + hoops)
    apart = min(d / 4.0, 8.0 * v["bar_diameter"], 24.0 * v["hoop_diameter"], 12.0 * INCH)
    if spacing > apart * (1.0 + 1e-9):
        ctx.warn("spacing_too_large", f"The hoops at the ends must be at most {apart:.4g} mm apart (21.3.3.2).")
    if force > strength * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high", f"The design shear force uses {100.0 * force / strength:.4g} % of the design strength."
        )
    needed = max(force / SHEAR - concrete, 0.0)
    if needed > 8.0 * root * b * d * (1.0 + 1e-9):
        ctx.warn("beam_too_small", "The beam is too small for this shear force. More hoops do not help (11.5.6.8).")
    return {
        "utilization": 100.0 * force / strength,
        "design_shear": force / 1000.0,
        "sway_shear": sway / 1000.0,
        "design_strength": strength / 1000.0,
        "concrete_part": SHEAR * concrete / 1000.0,
        "needed_hoops": 1000.0 * needed / (grip * d),
        "probable_hogging": first / 1e6,
        "probable_sagging": second / 1e6,
        "hogging_strength": BENDING * hogging / 1e6,
        "sagging_strength": BENDING * sagging / 1e6,
        "least_steel": least,
        "largest_steel": most,
        "largest_spacing": apart,
        "hoop_zone": 2.0 * h,
        "middle_spacing": d / 2.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam of a special moment frame (ACI 318-95)",
        version="1.0.0",
        summary="Steel limits, moment strengths, design shear from the probable moments and hoops at the ends of a frame beam in an earthquake zone, to ACI 318-95, 21.3.",
        keywords=(
            "special moment frame",
            "seismic beam",
            "probable moment strength",
            "capacity design",
            "hoops",
            "plastic hinge",
            "design shear force",
            "ACI 318",
            "抗震框架梁",
            "特殊抗弯框架",
            "强剪弱弯",
            "箍筋加密区",
            "美标抗震梁",
        ),
        inputs=(
            positive("width", "Width of the beam.", "mm", "b_w"),
            positive("height", "Overall depth of the beam.", "mm", "h"),
            positive("effective_depth", "Effective depth, for top and bottom bars.", "mm", "d"),
            positive("clear_span", "Clear span between the columns.", "m", "l_n"),
            positive("top_steel", "Top bars at the column.", "mm**2", "A_s"),
            positive("bottom_steel", "Bottom bars at the column.", "mm**2", "A_s2"),
            FC,
            FY,
            not_negative("load", "Factored load along the beam that acts together with the earthquake.", "kN/m", "w_u"),
            positive("hoop_area", "Area of all legs of one hoop.", "mm**2", "A_v"),
            positive("hoop_spacing", "Spacing of the hoops at the ends.", "mm", "s"),
            positive("hoop_diameter", "Diameter of the hoop bars.", "mm", "d_h"),
            positive("bar_diameter", "Diameter of the thinnest long bar.", "mm", "d_b"),
            FY_TIE,
            zero("axial_force", "Factored axial compression.", "kN", "P_u", "no axial force"),
            positive("column_width", "Width of the column, across the beam.", "mm", "c_2", False),
        ),
        outputs=(
            Output("utilization", "Design shear force over design shear strength.", "percent", "η"),
            Output("design_shear", "Design shear force at the column.", "kN", "V_e"),
            Output("sway_shear", "Part from the probable moments at both ends.", "kN", "V_p"),
            Output("design_strength", "Design shear strength.", "kN", "φV_n"),
            Output("concrete_part", "Part of the concrete, 0 if it must not count.", "kN", "φV_c"),
            Output("needed_hoops", "Needed area of the hoop legs per length.", "mm**2/m", "a_v"),
            Output("probable_hogging", "Probable moment with the top bars pulled.", "kN*m", "M_pr1"),
            Output("probable_sagging", "Probable moment with the bottom bars pulled.", "kN*m", "M_pr2"),
            Output("hogging_strength", "Design moment with the top bars pulled.", "kN*m", "φM_n1"),
            Output("sagging_strength", "Design moment with the bottom bars pulled.", "kN*m", "φM_n2"),
            Output("least_steel", "Least bars, top and bottom each.", "mm**2", "A_min"),
            Output("largest_steel", "Most bars, top and bottom each.", "mm**2", "A_max"),
            Output("largest_spacing", "Largest spacing of the hoops at the ends.", "mm", "s_max"),
            Output("hoop_zone", "Length with close hoops, from the face of the column.", "mm", "l_h"),
            Output("middle_spacing", "Largest spacing of the stirrups between.", "mm", "s_m"),
        ),
        formulas=(
            "M_pr = 1.25·A_s·f_yk·[d − 1.25·A_s·f_yk/(1.7·f_ck·b_w)]",
            "V_p = (M_pr1 + M_pr2)/l_n, V_e = V_p + w_u·l_n/2",
            "φV_n = φV_c + 0.85·A_v·f_yv·d/s, φV_c = 0.85·2·√f_ck·b_w·d in psi",
            "φV_c = 0 for V_p ≥ V_e/2 and P_u < b_w·h·f_ck/20",
            "φM_n = 0.90·A_s·f_yk·[d − A_s·f_yk/(1.7·f_ck·b_w)], φM_n2 ≥ φM_n1/2",
            "A_min = max(3·√f_ck, 200)·b_w·d/f_yk in psi, A_max = 0.025·b_w·d",
            "s_max = min(d/4, 8·d_b, 24·d_h, 12 in), l_h = 2·h, s_m = d/2",
        ),
        assumptions=(
            "Both ends of the beam have the same bars.",
            "The bars on the pressed side do not count for the moments. The slab does not count either.",
        ),
        limitations=(
            SCOPE_CODES,
            "For frames in regions of high seismic risk.",
            "The first hoop must be at most 2 in (51 mm) from the column (21.3.3.2). Lap splices are not allowed in the joint, near it and where the beam yields (21.3.2.3).",
        ),
        sources=(
            aci318("21.0", "Probable moment strength."),
            aci318("21.2", "Materials."),
            aci318("21.3", "Beams of frames."),
            aci318("9.3 and 11.3", "Strength factors and shear of the concrete."),
        ),
        related=(
            "mechanical/R-4604",
            "mechanical/R-6008",
            "mechanical/R-2601",
            "mechanical/R-2602",
            "mechanical/R-2807",
        ),
        formula=_formula,
    )
)
