"""mechanical/K-6103 — slewing column with rollers at its upper ring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6103"


def _formula(v, ctx):
    height, spread = v["bearing_distance"], math.radians(v["roller_angle"])
    load = v["load_factor"] * v["load_mass"] * GRAVITY
    own = v["slewing_mass"] * GRAVITY
    hang = load * v["radius"] + own * v["slewing_center"]
    front = (hang + v["wind_force"] * v["wind_height"]) / height
    side = v["side_force"] * v["side_height"] / height
    ring = math.hypot(front, side)
    if ring * height <= 1e-9 * load * v["radius"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the column is in balance and presses on no roller.",
            hint="Give a load, a wind force or a side force.",
        )
    turn = math.atan2(side, abs(front))
    low_x, low_y = front - v["wind_force"], side - v["side_force"]
    down = load + own
    first = ring * math.sin(spread + turn) / math.sin(2.0 * spread)
    other = ring * math.sin(spread - turn) / math.sin(2.0 * spread)
    if other < 0.0:
        ctx.warn(
            "one_group", "The force points outside the two roller groups, so one group lifts off. Take a wider angle."
        )
    low = math.hypot(low_x, low_y)
    moment = low * height
    result = {
        "weight_moment": hang,
        "ring_force": ring,
        "ring_direction": math.degrees(turn),
        "large_group": first,
        "small_group": other,
        "roller_load": first / v["rollers"],
        "lower_side": low,
        "lower_vertical": down,
        "column_moment": moment,
    }
    if v["section_modulus"] is not None and v["section_area"] is not None:
        result["column_stress"] = moment * 1000.0 / v["section_modulus"] + down * 10.0 / v["section_area"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Slewing column of a harbor crane: rollers and lower bearing",
        version="1.0.0",
        summary="Loads on the roller groups at the upper ring and on the lower bearing of a slewing column, from load, own weight, wind and side forces, with the moment and stress in the column.",
        keywords=(
            "slewing column crane roller load",
            "rotating column upper ring rollers",
            "harbor crane king post reactions",
            "转柱式 起重机 水平滚轮",
            "转柱 上支承 滚轮 压力",
            "门座起重机 转柱 下支承",
        ),
        inputs=(
            positive("load_mass", "Mass of load and hook block.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("radius", "Radius of the load.", "m", "R"),
            positive("slewing_mass", "Mass of all slewing parts.", "t", "m_u"),
            Param(
                "slewing_center",
                "Their center from the axis, on the side of the load. Negative: behind the axis.",
                unit="m",
                symbol="x_u",
            ),
            positive("bearing_distance", "Height from the lower bearing to the upper ring.", "m", "h"),
            optional_zero("wind_force", "Wind from behind, toward the load.", "kN", "W", "no wind"),
            optional_zero("wind_height", "Its height above the lower bearing.", "m", "h_W", "at the bearing"),
            optional_zero("side_force", "Side force on the jib from wind and slewing.", "kN", "F_s", "left out"),
            optional_zero("side_height", "Its height above the lower bearing.", "m", "h_s", "at the bearing"),
            Param(
                "roller_angle",
                "Angle of each of the two front roller groups from the plane of the jib.",
                unit="deg",
                symbol="α",
                hard_min=5.0,
                hard_max=80.0,
            ),
            positive("rollers", "Rollers in one group.", None, "n"),
            positive("section_modulus", "Section modulus of the column at the ring.", "cm**3", "W_c", required=False),
            positive("section_area", "Area of the column there.", "cm**2", "A_c", required=False),
        ),
        outputs=(
            Output("weight_moment", "Moment of load and own weight. Negative: backward.", "kN*m", "M"),
            Output("ring_force", "Side force on the upper ring.", "kN", "H_o"),
            Output("ring_direction", "Its angle from the plane of the jib.", "deg", "ψ"),
            Output("large_group", "Load of the roller group with the larger share.", "kN", "P_1"),
            Output("small_group", "Load of the other group.", "kN", "P_2"),
            Output("roller_load", "Largest load of one roller.", "kN", "P"),
            Output("lower_side", "Side force on the lower bearing.", "kN", "H_u"),
            Output("lower_vertical", "Weight on the lower bearing.", "kN", "V"),
            Output("column_moment", "Moment in the column at the ring.", "kN*m", "M_c"),
            Output("column_stress", "Largest stress in the column there.", "MPa", "σ"),
        ),
        formulas=(
            "M = g·(φ·m_Q·R + m_u·x_u), V = g·(φ·m_Q + m_u)",
            "H_x = (M + W·h_W)/h, H_y = F_s·h_s/h, H_o = √(H_x² + H_y²), tan ψ = H_y/|H_x|",
            "P_1, P_2 = H_o·sin(α ± ψ)/sin(2·α), P = P_1/n",
            "H_u = √[(H_x − W)² + (H_y − F_s)²], M_c = H_u·h",
            "σ = M_c/W_c + V/A_c",
        ),
        assumptions=(
            "The rollers sit on the column and turn with it. The lower bearing carries all weight.",
            "The rollers of a group share its load evenly, for example with a rocking beam.",
        ),
        limitations=(
            "A negative moment presses on the rear rollers. The loads then hold for a rear pair with the same angle.",
            "The contact stress between roller and ring needs its own check.",
            "The ring bends between the rollers, and the frame of the portal must hold the side force in every direction.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4306", "mechanical/K-6102", "mechanical/K-8001", "mechanical/K-1205"),
        formula=_formula,
    )
)
