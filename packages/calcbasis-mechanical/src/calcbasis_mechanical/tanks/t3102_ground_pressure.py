"""mechanical/T-3102 — pressure on the ground below a tank and its ringwall."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import DIAMETER, GRAVITY, OTHER_EDITIONS, WATER, api650, optional_zero, positive
from ._foundation import CONCRETE, LIQUID, SOIL

CALC_ID = "mechanical/T-3102"


def _formula(v, ctx):
    width, depth, d = v["wall_width"] / 1000.0, v["wall_height"], v["diameter"]
    liquid = WATER * v["specific_gravity"] * GRAVITY / 1000.0 * v["liquid_level"]
    concrete, soil = v["concrete_density"] * GRAVITY / 1000.0, v["soil_density"] * GRAVITY / 1000.0
    line = 4.0 * v["overturning_moment"] / (math.pi * d**2)
    steady = v["shell_load"] / width + concrete * depth
    full = steady + liquid / 2.0 + line / width
    empty = steady - line / width
    middle = liquid + soil * depth
    use = max(full, middle) / v["allowable_pressure"]
    if use > 1.0 + 1e-9:
        ctx.warn("ground_overloaded", f"The pressure is {100.0 * use:.0f} % of what the ground may carry.")
    if empty < 0.0:
        ctx.warn("wall_lifts", "The empty tank would lift the wall on the windward side. Check mechanical/T-3107.")
    return {
        "utilization": 100.0 * use,
        "wall_pressure": full,
        "fill_pressure": middle,
        "steady_pressure": steady + liquid / 2.0,
        "smallest_pressure": empty,
        "moment_line_load": line,
        "needed_width": 1000.0 * (v["shell_load"] + line) / (v["allowable_pressure"] - liquid / 2.0 - concrete * depth)
        if v["allowable_pressure"] > liquid / 2.0 + concrete * depth
        else None,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ground pressure below a storage tank and its ringwall",
        version="1.0.0",
        summary="Pressure on the ground below the ringwall and below the fill of a storage tank, with the liquid, the weight of the shell and the overturning moment of wind or earthquake, against the allowable soil pressure.",
        keywords=(
            "tank foundation soil bearing pressure",
            "ringwall bearing pressure",
            "ground pressure under a storage tank",
            "tank foundation wind moment",
            "储罐地基承载力",
            "环墙基底压力",
            "储罐基础底压力",
        ),
        inputs=(
            DIAMETER,
            positive("shell_load", "Weight of shell, roof share and snow on one metre of wall.", "kN/m", "w"),
            positive("liquid_level", "Level of the liquid.", "m", "H"),
            LIQUID,
            positive("wall_width", "Width of the ringwall at the ground.", "mm", "b"),
            positive("wall_height", "Height of the ringwall.", "m", "h_w", hard_max=5.0),
            optional_zero(
                "overturning_moment", "Moment of wind or earthquake on the shell.", "kN*m", "M", "no wind or earthquake"
            ),
            positive("allowable_pressure", "Allowable gross pressure on the ground at the foot.", "kPa", "q_a"),
            CONCRETE,
            SOIL,
        ),
        outputs=(
            Output("utilization", "Largest pressure over allowable pressure.", "percent", "η"),
            Output("wall_pressure", "Largest pressure below the wall, tank full.", "kPa", "p_max"),
            Output("fill_pressure", "Pressure below the fill at the same depth.", "kPa", "p_f"),
            Output("steady_pressure", "Pressure below the wall without wind or earthquake.", "kPa", "p_w"),
            Output("smallest_pressure", "Smallest pressure below the wall, tank empty.", "kPa", "p_min"),
            Output("moment_line_load", "Load on one metre of wall from the moment.", "kN/m", "w_M"),
            Output("needed_width", "Width at which the ground below the wall is just loaded fully.", "mm", "b_req"),
        ),
        formulas=(
            "w_M = 4·M/(π·D²)",
            "p_w = w/b + γ_c·h_w + γ_L·H/2, p_max = p_w + w_M/b, γ = ρ·g, ρ_L = 1000·G",
            "p_min = w/b + γ_c·h_w − w_M/b, p_f = γ_L·H + γ_s·h_w",
            "η = max(p_max, p_f)/q_a, b_req = (w + w_M)/(q_a − γ_L·H/2 − γ_c·h_w)",
        ),
        assumptions=(
            "The wall is narrow against the diameter, so the moment gives a line load like in a thin ring.",
            "The shell stands on the middle of the wall. The pressure is even over the width of the wall.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "The allowable pressure comes from a soil report. Settlement often decides before strength, and this does not compute it.",
            "In an earthquake the edge of the liquid can press more than this. API 650, Appendix E has its own rule for it.",
        ),
        sources=(
            api650(
                "5.12.13 and Appendix B, B.4.2.2",
                "The ringwall must keep within the allowable soil pressure, also under wind and earthquake. The pressures are our own statics.",
            ),
        ),
        related=("mechanical/T-3101", "mechanical/T-5101", "mechanical/T-6004", "mechanical/T-3104"),
        formula=_formula,
    )
)
