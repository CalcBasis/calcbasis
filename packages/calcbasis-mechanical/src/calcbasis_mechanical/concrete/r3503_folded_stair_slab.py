"""mechanical/R-3503 — Folded stair slab with a landing (GB/T 50010)."""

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
    gb50010,
    limit_depth,
    one_side_steel,
    statics,
    stress_block,
)

CALC_ID = "mechanical/R-3503"


def _formula(v, ctx):
    grade, steel = v["concrete"], v["steel"]
    fc, ft = CONCRETE[grade][:2]
    fy = STEEL[steel][1]
    rise, going, thick = v["rise"], v["going"], v["thickness"]
    h0 = thick - v["bar_edge"]
    if h0 <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: bar_edge must be below thickness.", hint="It is the cover and half a bar."
        )
    cosine = going / math.hypot(going, rise)
    kg, kq = v["dead_factor"], v["live_factor"]
    weight = v["unit_weight"] / 1e3
    slope = (
        kg * (weight * (thick / cosine + rise / 2.0) + v["finish_load"] * (going + rise) / going + v["other_load"])
        + kq * v["live_load"]
    )
    flat = kg * (weight * thick + v["finish_load"] + v["other_load"]) + kq * v["live_load"]
    run, rest = v["flight_length"], v["landing_length"]
    span = run + rest
    left = (slope * run * (rest + run / 2.0) + flat * rest**2 / 2.0) / span
    right = slope * run + flat * rest - left
    kink = right * rest - flat * rest**2 / 2.0
    top = left**2 / (2.0 * slope) if left <= slope * run else right**2 / (2.0 * flat)
    place = left / slope if left <= slope * run else span - right / flat
    stress = stress_block(grade)[0] * fc
    main = one_side_steel(top * 1e6, 1000.0, h0, stress, fy)
    if main is None or main[1] > limit_depth(grade, steel) * h0:
        raise CalcError("out_of_scope", f"{CALC_ID}: the slab is too thin for this moment.", hint="Make it thicker.")
    corner = one_side_steel(kink * 1e6, 1000.0, h0, stress, fy)[0]
    least = max(0.0015 if steel == "HRB500" else 0.0020, 0.45 * ft / fy) * 1000.0 * thick
    angle = math.acos(cosine)
    d = v["bar_diameter"]
    shape = 0.16 if steel == "HPB300" else 0.14
    anchor = max(shape * fy / min(ft, CONCRETE["C60"][1]) * d * (1.1 if d > 25.0 and steel != "HPB300" else 1.0), 200.0)
    shear = max(left * cosine, right)
    strength = 0.7 * ft * h0
    if shear > strength * (1.0 + 1e-9):
        ctx.warn("shear", "The shear force is above the strength of a slab without stirrups. Make the slab thicker.")
    if span * 1e3 / thick > 30.0 * (1.0 + 1e-9):
        ctx.warn("slender", "The span is more than 30 times the thickness. GB/T 50010, 9.1.2 advises a thicker slab.")
    return {
        "moment": top,
        "steel_needed": max(main[0], least),
        "corner_moment": kink,
        "corner_steel": max(corner, least),
        "anchorage": anchor,
        "burst_force": 2.0 * fy * corner * math.sin(angle / 2.0) / 1e3,
        "flight_load": slope,
        "landing_load": flat,
        "flight_reaction": left,
        "landing_reaction": right,
        "peak_place": place,
        "least_steel": least,
        "angle": math.degrees(angle),
        "shear_utilization": 100.0 * shear / strength,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Folded stair slab with a landing (GB/T 50010)",
        version="1.0.0",
        summary="Moments and bars of a stair slab that runs into a landing in one piece, and the bars at the inner corner where the slab bends.",
        keywords=(
            "folded stair",
            "stair slab",
            "landing",
            "inner corner",
            "kinked slab",
            "GB/T 50010",
            "折板楼梯",
            "折板式楼梯",
            "内折角配筋",
            "楼梯平台",
            "梯段板",
        ),
        inputs=(
            positive("flight_length", "Plan length of the sloping part.", "m", "l_1"),
            positive("landing_length", "Length of the flat part, up to its support.", "m", "l_2"),
            positive("rise", "Height of one step.", "mm", "r"),
            positive("going", "Plan depth of one step.", "mm", "g_s"),
            positive("thickness", "Thickness of the slab, the same in both parts.", "mm", "t"),
            positive("bar_diameter", "Diameter of the main bars.", "mm", "d"),
            CONCRETE_GRADE,
            BARS,
            not_negative("live_load", "Live load on the plan area.", "kPa", "q_k"),
            zero("finish_load", "Finish per area of its surface.", "kPa", "g_f", "no finish"),
            zero("other_load", "Plaster and railing per plan area.", "kPa", "g_o", "no other load"),
            Param(
                "bar_edge",
                "From the bottom face to the centre of the main bars.",
                unit="mm",
                symbol="a_s",
                default=25.0,
                default_reason="15 mm cover and a bar of 12 mm, rounded up",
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
            Output("moment", "Largest moment per metre of width.", "kN*m/m", "M"),
            Output("steel_needed", "Bottom bars.", "mm**2/m", "A_s"),
            Output("corner_moment", "Moment at the bend.", "kN*m/m", "M_k"),
            Output("corner_steel", "Bars needed at the bend, in each of the two crossing sets.", "mm**2/m", "A_k"),
            Output("anchorage", "Least length of each set of bars beyond the point where they cross.", "mm", "l_a"),
            Output(
                "burst_force", "Force that would push off the cover if the bars ran around the corner.", "kN/m", "F"
            ),
            Output("flight_load", "Design load of the sloping part per plan area.", "kPa", "p_1"),
            Output("landing_load", "Design load of the flat part.", "kPa", "p_2"),
            Output("flight_reaction", "Load on the support of the flight.", "kN/m", "R_1"),
            Output("landing_reaction", "Load on the support of the landing.", "kN/m", "R_2"),
            Output("peak_place", "Distance of the largest moment from the support of the flight, in plan.", "m", "x_m"),
            Output("least_steel", "Least bars of the slab.", "mm**2/m", "A_min"),
            Output("angle", "Slope of the flight.", "deg", "α"),
            Output("shear_utilization", "Shear force over the strength of the concrete.", "percent", "η_v"),
        ),
        formulas=(
            "p_1 = γ_G·(γ·(t/cos α + r/2) + g_f·(g_s + r)/g_s + g_o) + γ_Q·q_k",
            "p_2 = γ_G·(γ·t + g_f + g_o) + γ_Q·q_k",
            "R_1 = (p_1·l_1·(l_2 + l_1/2) + p_2·l_2²/2)/(l_1 + l_2), R_2 = p_1·l_1 + p_2·l_2 - R_1",
            "M = R_1²/(2·p_1) at x_m = R_1/p_1; if x_m > l_1: M = R_2²/(2·p_2)",
            "M_k = R_2·l_2 - p_2·l_2²/2",
            "A_s and A_k for a rectangle 1 m wide, at least A_min",
            "l_a = α_b·f_y/f_t·d ≥ 200 mm, α_b = 0.14 (ribbed), 0.16 (plain)",
            "F = 2·f_y·A·sin(α/2), A for M_k alone",
        ),
        assumptions=(
            "The slab rests freely on its two outer supports. There is no beam at the bend.",
            "The loads spread evenly over the plan.",
        ),
        limitations=(
            SCOPE,
            "9.2.12 is written for beams with stirrups. A slab has none, so the bars from both sides must cross at the inner corner and end in the pressed zone.",
            "The anchorage length holds for the usual case of 8.3.2 with factor 1.0 (1.1 above 25 mm).",
            "A slab that is built into walls also needs top bars at its ends (R-3002).",
            "Stairs in an earthquake need more.",
        ),
        sources=(
            statics,
            gb50010("6.2.10, 8.3.1, 8.5.1, 9.2.12", "Bending, anchorage, least steel and the inner corner of a beam."),
            gb55001("3.1.13", "Partial factors."),
        ),
        related=(
            "mechanical/R-3501",
            "mechanical/R-3502",
            "mechanical/R-2108",
        ),
        formula=_formula,
    )
)
