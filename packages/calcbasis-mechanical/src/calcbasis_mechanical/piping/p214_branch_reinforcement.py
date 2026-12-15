"""mechanical/P-214 — ASME B31.3 area replacement for welded branch connections."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import ALLOWABLE, ALLOWANCES, COEFFICIENT_Y, MILL_TOLERANCE, PRESSURE, WELD_REDUCTION

CALC_ID = "mechanical/P-214"

B313_BRANCH = Source(
    title="ASME B31.3, Process Piping, para. 304.3.3, reinforcement of welded branch connections",
    license_status="method_cited",
    note="Required area A_1 = t_h·d_1·(2 − sin β); available areas A_2 = (2·d_2 − d_1)·(T_h − t_h − c) in the "
    "run, A_3 = 2·L_4·(T_b − t_b − c)/sin β in the branch, and A_4 from the pad and welds inside the zone. "
    "d_1 = (D_b − 2·(T_b − c))/sin β; d_2 is the greater of d_1 and (T_b − c) + (T_h − c) + d_1/2, but not more "
    "than D_h; L_4 is the lesser of 2.5·(T_h − c) and 2.5·(T_b − c) + T_r. T_h and T_b are minimum walls "
    "(nominal less mill tolerance). Restated from general knowledge of the code, not read against the current "
    "edition. B31.1 para. 104.3.1 and GB 50316 use the same area replacement idea with their own details.",
)


def _thickness(p, od, s, e, w, y):
    return p * od / (2.0 * (s * e * w + p * y))


def _formula(v, ctx):
    p, c, u = v["design_pressure"], v["allowances"], v["mill_tolerance"]
    w, y = v["weld_strength_reduction"], v["coefficient_y"]
    dh, db = v["header_outside_diameter"], v["branch_outside_diameter"]
    if db > dh:
        raise CalcError(
            "invalid_value",
            "The branch must not be larger than the header.",
            hint="Give the run pipe as the header and the smaller pipe as the branch.",
        )
    beta = math.radians(v["branch_angle"])
    sin_b = math.sin(beta)
    s_h = v["allowable_stress"]
    s_b = v["branch_allowable_stress"] if v["branch_allowable_stress"] is not None else s_h
    t_h = _thickness(p, dh, s_h, v["header_quality_factor"], w, y)
    t_b = _thickness(p, db, s_b, v["branch_quality_factor"], w, y)
    th_min = v["header_thickness"] * (1.0 - u)
    tb_min = v["branch_thickness"] * (1.0 - u)
    if th_min - c <= 0.0 or tb_min - c <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The mill tolerance and allowances use up the whole wall of the header or branch.",
            hint="Check the thicknesses and the allowances.",
        )
    pad_t, pad_d = v["pad_thickness"], v["pad_outside_diameter"]
    if (pad_t is None) != (pad_d is None):
        raise CalcError(
            "missing_input",
            "pad_thickness and pad_outside_diameter must be given together.",
            hint="Leave both out for an unreinforced branch.",
        )
    d1 = (db - 2.0 * (tb_min - c)) / sin_b
    if d1 <= 0.0:
        raise CalcError(
            "invalid_value",
            "The branch wall is thicker than its radius.",
            hint="Check branch_thickness and its unit.",
        )
    d2 = min(max(d1, (tb_min - c) + (th_min - c) + d1 / 2.0), dh)
    l4 = min(2.5 * (th_min - c), 2.5 * (tb_min - c) + (pad_t or 0.0))
    a1 = t_h * d1 * (2.0 - sin_b)
    a2 = max((2.0 * d2 - d1) * (th_min - t_h - c), 0.0)
    a3 = max(2.0 * l4 * (tb_min - t_b - c) / sin_b, 0.0) * min(s_b / s_h, 1.0)
    a_pad = 0.0
    if pad_t is not None:
        width = min(pad_d, 2.0 * d2) - db / sin_b
        if width <= 0.0:
            raise CalcError(
                "invalid_value",
                "The pad outside diameter is not larger than the branch opening.",
                hint="Give the outside diameter of the pad measured along the run.",
            )
        s_r = v["pad_allowable_stress"] if v["pad_allowable_stress"] is not None else s_h
        a_pad = width * pad_t * min(s_r / s_h, 1.0)
        if pad_d > 2.0 * d2:
            ctx.warn(
                "pad_wider_than_zone",
                f"Only the part of the pad inside the reinforcement zone (2·d_2 = {2.0 * d2:.0f} mm) counts.",
            )
    a4 = a_pad + v["weld_area"]
    total = a2 + a3 + a4
    if th_min - c < t_h or tb_min - c < t_b:
        ctx.warn(
            "wall_below_pressure_design_thickness",
            "The header or branch wall is itself thinner than the pressure design thickness.",
        )
    if total < a1:
        ctx.warn(
            "reinforcement_insufficient",
            f"Available area {total:.0f} mm² is less than the required {a1:.0f} mm²: add or enlarge a pad, "
            "thicken the pipe, or use a reinforced fitting.",
        )
    return {
        "required_area": a1,
        "available_area": total,
        "area_ratio": total / a1,
        "run_area": a2,
        "branch_area": a3,
        "pad_weld_area": a4,
        "opening_length": d1,
        "zone_half_width": d2,
        "zone_height": l4,
        "header_design_thickness": t_h,
        "branch_design_thickness": t_b,
    }


def _wall(name, text, symbol):
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


def _quality(name, text, symbol):
    return Param(name, text, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, hard_max=1.0)


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 branch reinforcement by area replacement",
        version="1.0.0",
        summary=(
            "Area replacement check of a welded branch connection (stub-in or stub-on, with or without a "
            "reinforcing pad) under internal pressure by ASME B31.3 para. 304.3.3: required area A_1 against "
            "the excess metal in the run, the branch, the pad and the welds inside the reinforcement zone."
        ),
        keywords=(
            "branch reinforcement",
            "area replacement method",
            "reinforcing pad",
            "B31.3 304.3.3",
            "stub-in branch connection",
            "支管补强",
            "面积补偿法",
            "补强圈",
        ),
        inputs=(
            PRESSURE,
            _wall("header_outside_diameter", "Outside diameter of the header (run pipe).", "D_h"),
            _wall("header_thickness", "Nominal wall thickness of the header.", "T_h"),
            _wall("branch_outside_diameter", "Outside diameter of the branch pipe.", "D_b"),
            _wall("branch_thickness", "Nominal wall thickness of the branch.", "T_b"),
            Param(
                "branch_angle",
                "Smaller angle β between the branch and header axes.",
                unit="deg",
                symbol="β",
                default=90.0,
                default_reason="a right-angle branch, the usual case",
                hard_min=45.0,
                hard_max=90.0,
            ),
            ALLOWABLE,
            Param(
                "branch_allowable_stress",
                "Allowable stress of the branch material. Optional: taken equal to the header when omitted.",
                unit="MPa",
                symbol="S_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _quality(
                "header_quality_factor",
                "Quality factor E for the header thickness t_h. Use 1.0 when the branch does not cut the "
                "longitudinal weld of the header. No default.",
                "E_h",
            ),
            _quality("branch_quality_factor", "Quality factor E of the branch pipe. No default.", "E_b"),
            WELD_REDUCTION,
            COEFFICIENT_Y,
            ALLOWANCES,
            MILL_TOLERANCE,
            Param(
                "pad_thickness",
                "Thickness of the reinforcing pad. Optional, with pad_outside_diameter.",
                unit="mm",
                symbol="T_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pad_outside_diameter",
                "Outside diameter of the reinforcing pad, measured along the run.",
                unit="mm",
                symbol="D_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pad_allowable_stress",
                "Allowable stress of the pad material. Optional: taken equal to the header when omitted.",
                unit="MPa",
                symbol="S_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "weld_area",
                "Cross-section of the attachment fillet welds inside the reinforcement zone, both sides.",
                unit="mm**2",
                symbol="A_w",
                default=0.0,
                default_reason="leaving the welds out is on the safe side",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("area_ratio", "Available area divided by required area; 1 or more passes.", "", "U_A"),
            Output("required_area", "Required reinforcement area.", "mm**2", "A_1"),
            Output("available_area", "Sum of A_2, A_3 and A_4.", "mm**2", "A_avail"),
            Output("run_area", "Excess metal in the header wall.", "mm**2", "A_2", intermediate=True),
            Output("branch_area", "Excess metal in the branch wall.", "mm**2", "A_3", intermediate=True),
            Output("pad_weld_area", "Pad and weld metal in the zone.", "mm**2", "A_4", intermediate=True),
            Output("opening_length", "Effective length removed from the header.", "mm", "d_1", intermediate=True),
            Output("zone_half_width", "Half width of the reinforcement zone.", "mm", "d_2", intermediate=True),
            Output("zone_height", "Height of the zone along the branch.", "mm", "L_4", intermediate=True),
            Output("header_design_thickness", "Pressure design thickness of the header.", "mm", "t_h"),
            Output("branch_design_thickness", "Pressure design thickness of the branch.", "mm", "t_b"),
        ),
        formulas=(
            "t = P·D/(2·(S·E·W + P·Y))",
            "d_1 = (D_b − 2·(T_b − c))/sin β",
            "d_2 = max(d_1, (T_b − c) + (T_h − c) + d_1/2) ≤ D_h",
            "L_4 = min(2.5·(T_h − c), 2.5·(T_b − c) + T_r)",
            "A_1 = t_h·d_1·(2 − sin β)",
            "A_2 = (2·d_2 − d_1)·(T_h − t_h − c)",
            "A_3 = 2·L_4·(T_b − t_b − c)/sin β",
            "A_4 = (D_r − D_b/sin β)·T_r·S_r/S_h + A_w",
            "A_2 + A_3 + A_4 ≥ A_1",
        ),
        assumptions=(
            "T_h and T_b in the formulas are the minimum walls: the nominal thicknesses given, reduced by the "
            "mill tolerance.",
            "Branch and pad metal weaker than the header is counted in the ratio of allowable stresses; "
            "stronger metal gets no extra credit.",
            "The pad counts only inside the zone width 2·d_2, and negative excess areas are taken as zero.",
        ),
        limitations=(
            "Internal pressure only; external loads and thermal moments on the branch need the stress "
            "intensification factors of mechanical/P-607.",
            "Listed fittings (tees, integrally reinforced outlets) are qualified by their own standards and "
            "need no area replacement.",
            "The rule is intended for D_h/T_h below 100 and branch to header diameter ratios up to 1; closely "
            "spaced branches with overlapping zones, extruded outlets and external pressure are not covered.",
            "Weld sizes and pad vent holes required by the code are not checked.",
        ),
        sources=(B313_BRANCH,),
        related=("mechanical/P-201", "mechanical/P-607", "mechanical/P-126", "mechanical/P-213"),
        formula=_formula,
    )
)
