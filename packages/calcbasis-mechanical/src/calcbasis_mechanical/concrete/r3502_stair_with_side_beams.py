"""mechanical/R-3502 — Stair with side beams (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ..loads._gb_live_sources import gb55001
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    crushing,
    gb50010,
    least_ratio,
    limit_depth,
    one_side_steel,
    statics,
    stirrup_strength,
    stress_block,
)

CALC_ID = "mechanical/R-3502"


def _formula(v, ctx):
    grade, steel = v["concrete"], v["steel"]
    fc, ft = CONCRETE[grade][:2]
    fy = STEEL[steel][1]
    stress = stress_block(grade)[0] * fc
    rise, going, thick = v["rise"], v["going"], v["thickness"]
    b, h = v["beam_width"], v["beam_height"]
    cosine = going / math.hypot(going, rise)
    mean = thick / cosine + rise / 2.0
    h0, deep = mean - v["bar_edge"], h - v["beam_bar_edge"]
    if h0 <= 0.0 or deep <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars lie outside the concrete.",
            hint="Check bar_edge, beam_bar_edge, thickness and beam_height.",
        )
    if h * cosine <= thick:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the side beam must be deeper than the slab.",
            hint="beam_height is measured at right angles to the slope.",
        )
    kg, kq = v["dead_factor"], v["live_factor"]
    dead = v["unit_weight"] * mean / 1e3 + v["finish_load"] * (going + rise) / going
    area_load = kg * dead + kq * v["live_load"]
    step = area_load * going / 1e3
    moment = step * v["step_span"] ** 2 / 8.0
    low = max(0.0015 if steel == "HRB500" else 0.0020, 0.45 * ft / fy) * going * mean
    small = one_side_steel(moment * 1e6, going, h0, stress, fy)
    beam_load = area_load * (v["step_span"] / 2.0 + b / 1e3) + kg * (
        v["unit_weight"] * b * max(h - thick, 0.0) / 1e6 / cosine + v["railing_load"]
    )
    span = v["span"]
    large = beam_load * span**2 / 8.0
    shear = beam_load * span * cosine / 2.0
    main = one_side_steel(large * 1e6, b, deep, stress, fy)
    limit = limit_depth(grade, steel)
    if small is None or small[1] > limit * h0 or main is None or main[1] > limit * deep:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a section is too small for its moment.",
            hint="Make the slab thicker or the side beam deeper.",
        )
    strength = 0.7 * ft * b * deep / 1e3
    fyv = stirrup_strength(v["stirrup_steel"])
    stirrups = max((shear - strength) * 1e3 / (fyv * deep), 0.0)
    if shear > strength:
        stirrups = max(stirrups, 0.24 * ft / fyv * b)
    top = 0.25 * crushing(grade) * fc * b * deep / 1e3
    if shear > top * (1.0 + 1e-9):
        ctx.warn("beam_too_small", "The shear force is above the limit of the side beam. Make it wider or deeper.")
    return {
        "step_steel": max(small[0], low),
        "beam_steel": max(main[0], least_ratio(grade, steel) * b * h),
        "beam_stirrups": 1e3 * stirrups,
        "design_load": area_load,
        "step_moment": moment,
        "step_depth": mean,
        "beam_load": beam_load,
        "beam_moment": large,
        "beam_shear": shear,
        "shear_strength": strength,
        "beam_reaction": beam_load * span / 2.0,
        "angle": math.degrees(math.acos(cosine)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stair with side beams (GB/T 50010)",
        version="1.0.0",
        summary="Bars of one step and of the two side beams of a stair whose steps span across the flight, with the load on the landing beams.",
        keywords=(
            "staircase",
            "side beam stair",
            "stringer",
            "step slab",
            "GB/T 50010",
            "梁式楼梯",
            "踏步板",
            "斜梁",
            "楼梯配筋",
            "梯段梁",
        ),
        inputs=(
            positive("span", "Plan length of the flight.", "m", "l"),
            positive("step_span", "Clear distance between the two side beams.", "m", "l_s"),
            positive("rise", "Height of one step.", "mm", "r"),
            positive("going", "Plan depth of one step.", "mm", "g_s"),
            positive("thickness", "Thickness of the slab below the steps, at right angles to the slope.", "mm", "t"),
            positive("beam_width", "Width of one side beam.", "mm", "b"),
            positive("beam_height", "Height of the side beam, at right angles to the slope.", "mm", "h"),
            CONCRETE_GRADE,
            BARS,
            STIRRUP_STEEL,
            not_negative("live_load", "Live load on the plan area.", "kPa", "q_k"),
            zero("finish_load", "Finish on treads and risers per area of its surface.", "kPa", "g_f", "no finish"),
            zero("railing_load", "Railing on one side beam, per plan length.", "kN/m", "g_r", "no railing"),
            Param(
                "bar_edge",
                "From the bottom of the slab to the centre of its bars.",
                unit="mm",
                symbol="a_s",
                default=20.0,
                default_reason="15 mm cover and a bar of 10 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_bar_edge",
                "From the bottom of the side beam to the centre of its bars.",
                unit="mm",
                symbol="a_b",
                default=40.0,
                default_reason="one layer of bars with stirrups",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unit_weight",
                "Unit weight of the concrete.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dead_factor",
                "Partial factor of the dead load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "live_factor",
                "Partial factor of the live load.",
                unit="1",
                symbol="γ_Q",
                default=1.5,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("step_steel", "Bars of one step.", "mm**2", "A_1"),
            Output("beam_steel", "Bottom bars of one side beam.", "mm**2", "A_s"),
            Output(
                "beam_stirrups",
                "Stirrups of one side beam that the shear force needs. 0 if the least spacing rules are enough.",
                "mm**2/m",
                "a_v",
            ),
            Output("design_load", "Design load per plan area.", "kPa", "p"),
            Output("step_moment", "Moment of one step.", "kN*m", "M_1"),
            Output("step_depth", "Mean height of a step with its slab.", "mm", "h_1"),
            Output("beam_load", "Design load of one side beam per plan length.", "kN/m", "q"),
            Output("beam_moment", "Moment of one side beam.", "kN*m", "M"),
            Output("beam_shear", "Shear force of one side beam.", "kN", "V"),
            Output("shear_strength", "Shear strength of its concrete.", "kN", "V_c"),
            Output("beam_reaction", "Load of one side beam on the landing beam.", "kN", "R"),
            Output("angle", "Slope of the flight.", "deg", "α"),
        ),
        formulas=(
            "h_1 = t/cos α + r/2, cos α = g_s/√(g_s² + r²)",
            "p = γ_G·(γ·h_1 + g_f·(g_s + r)/g_s) + γ_Q·q_k",
            "M_1 = p·g_s·l_s²/8, and A_1 for a rectangle g_s × h_1",
            "q = p·(l_s/2 + b) + γ_G·(γ·b·(h - t)/cos α + g_r)",
            "M = q·l²/8, V = q·l·cos α/2, R = q·l/2",
            "A_s for a rectangle b × h, V_c = 0.7·f_t·b·h_0",
            "a_v = (V - V_c)/(f_yv·h_0), at least 0.24·f_t·b/f_yv if V > V_c",
        ),
        assumptions=(
            "Each step works as a small simple beam of its mean height.",
            "The side beams are simple beams with a rectangular section; the help of the steps is left out, on the safe side.",
            "Both side beams carry half of the flight.",
        ),
        limitations=(
            SCOPE,
            "For a flight with two side beams. A stair without them is in R-3501.",
            "The pull or push along the slope is left out, because it does not change the moments.",
            "Stairs in an earthquake need more, for example sliding supports.",
        ),
        sources=(
            statics,
            gb50010("6.2.10, 6.3.4, 8.5.1, 9.2.9", "Bending, shear and least steel."),
            gb55001("3.1.13", "Partial factors."),
        ),
        related=(
            "mechanical/R-3501",
            "mechanical/R-3503",
        ),
        formula=_formula,
    )
)
