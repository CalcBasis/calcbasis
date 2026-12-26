"""mechanical/N-5116 — condensate flow and pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_WATER, MEASURES_WATER, missing, own, scope_error
from ._smoke import AIR

CALC_ID = "mechanical/N-5116"


def _formula(v, ctx):
    air = (v["air_flow"], v["entering_humidity"], v["leaving_humidity"])
    if v["cooling_load"] is not None:
        if any(x is not None for x in air):
            raise scope_error(CALC_ID, "the air and the cooling load are both given.", "Give only one of them.")
        water = v["specific_condensate"] * v["cooling_load"]
    elif any(x is None for x in air):
        raise missing(
            CALC_ID,
            "the condensate cannot be found.",
            "Give air_flow, entering_humidity and leaving_humidity, or cooling_load.",
        )
    else:
        water = v["air_density"] * air[0] * (air[1] - air[2]) / 1000.0
        if water <= 0.0:
            raise scope_error(CALC_ID, "the coil takes no water from the air.", "leaving_humidity must be lower.")
    angle = 2.0 * math.acos(1.0 - 2.0 * v["filling"])
    area, radius = (angle - math.sin(angle)) / 8.0, (1.0 - math.sin(angle) / angle) / 4.0  # for d = 1 m
    speed = radius ** (2 / 3) * math.sqrt(v["slope"]) / v["roughness"]
    unit = 3.6e6 * area * speed
    size = (water / unit) ** 0.375
    out = {"condensate": water, "needed_diameter": 1000.0 * size, "velocity": speed * size ** (2 / 3)}
    if v["slope"] < 0.003 * (1.0 - 1e-9):
        ctx.warn("small_slope", "Clause 8.5.23 of GB 50736 does not allow a slope below 0.003.")
    if v["inner_diameter"] is not None:
        out["capacity"] = unit * (v["inner_diameter"] / 1000.0) ** (8 / 3)
        out["utilization"] = water / out["capacity"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("pipe_too_small", "The chosen pipe cannot carry the condensate at this filling.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Condensate of cooling coils: flow and size of the drain pipe",
        version="1.0.0",
        summary=(
            "Condensate of a cooling coil from the air flow and its humidity before and after, or roughly from "
            "the cooling load, and the inner diameter of a sloped drain pipe that carries it partly filled."
        ),
        keywords=(
            "condensate flow",
            "condensate drain",
            "drain pipe size",
            "cooling coil water",
            "sloped pipe",
            "partly filled pipe",
            "冷凝水量",
            "凝结水管",
            "冷凝水管径",
            "析湿量",
            "冷凝水坡度",
        ),
        inputs=(
            Param(
                "air_flow",
                "Air through the coil.",
                unit="m**3/h",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "entering_humidity",
                "Humidity ratio of the air before the coil.",
                unit="g/kg",
                symbol="w_1",
                hard_min=0.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "leaving_humidity",
                "Humidity ratio of the air after the coil.",
                unit="g/kg",
                symbol="w_2",
                hard_min=0.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "cooling_load",
                "Cooling load of the units on the pipe, for the rough estimate instead of the air.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "specific_condensate",
                "Condensate per cooling load.",
                unit="kg/(h*kW)",
                symbol="g_w",
                hard_min=0.05,
                hard_max=1.5,
                soft_min=0.4,
                soft_max=0.8,
                range_reason="clause 8.5.23 of GB 50736",
                default=0.8,
                default_reason="upper value of clause 8.5.23 of GB 50736",
            ),
            Param(
                "slope",
                "Slope of the pipe.",
                symbol="i",
                hard_min=0.0005,
                hard_max=0.2,
                default=0.005,
                default_reason="advised for mains in clause 8.5.23 of GB 50736",
            ),
            Param(
                "filling",
                "Depth of the water over the inner diameter.",
                symbol="h_d",
                hard_min=0.05,
                hard_max=0.8,
                default=0.5,
                default_reason="half full, so that air can pass",
            ),
            Param(
                "roughness",
                "Roughness coefficient of Manning.",
                symbol="n_m",
                hard_min=0.007,
                hard_max=0.03,
                default=0.012,
                default_reason="between smooth plastic and galvanized steel",
            ),
            Param(
                "inner_diameter",
                "Inner diameter of the chosen pipe.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            AIR,
        ),
        outputs=(
            Output("condensate", "Condensate.", "kg/h", "M_w"),
            Output("needed_diameter", "Smallest inner diameter.", "mm", "d_m"),
            Output("capacity", "Flow that the chosen pipe carries at this filling.", "kg/h", "M_d"),
            Output("utilization", "Condensate over the capacity.", "1", "u"),
            Output("velocity", "Water velocity in the smallest pipe.", "m/s", "v"),
        ),
        formulas=(
            "M_w = ρ·V·(w_1 − w_2)/1000, or g_w·Q",
            "φ = 2·arccos(1 − 2·h_d)",
            "A = d²·(φ − sin φ)/8, R = d·(1 − sin φ/φ)/4",
            "M_d = 3600·1000·A·R^(2/3)·√i/n_m",
            "d_m = d·(M_w/M_d)^(3/8)",
            "v = R^(2/3)·√i/n_m at d_m",
            "u = M_w/M_d",
        ),
        assumptions=(
            "The flow in the pipe is steady and uniform (Manning), with a free surface.",
            "The specific volume of the air counts for dry air of the given density.",
        ),
        limitations=(
            (
                "Short runs, bends, dirt and slime need more than this. Do not go below the size of the drain pan "
                "outlet and usual practice, about DN 25."
            ),
            (
                "Clause 8.5.23 of GB 50736 asks for a slope of 0.010 at drain pans and 0.005, never below 0.003, in "
                "mains."
            ),
            "The drain pan needs a trap: see mechanical/N-5117.",
            "Take the most humid case, which is not always the one with the highest load.",
        ),
        sources=(
            GB_50736_WATER,
            MEASURES_WATER,
            own(
                "Balance of the water in the air and the equation of Manning",
                "The geometry of the partly filled circle gives area and hydraulic radius.",
            ),
        ),
        related=(
            "mechanical/N-5117",
            "mechanical/N-5003",
            "mechanical/P-308",
        ),
        formula=_formula,
    )
)
