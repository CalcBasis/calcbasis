"""mechanical/N-9001 — range, approach and effectiveness of a cooling tower."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EGG_TOWER, NPTEL_TOWER, WATER_HEAT, one_of, positive, scope_error
from ._tower import COLD, HOT

CALC_ID = "mechanical/N-9001"


def _formula(v, ctx):
    hot, cold, wet = v["hot_water_temperature"], v["cold_water_temperature"], v["wet_bulb"]
    if cold >= hot:
        raise scope_error(CALC_ID, "the cold water is not colder than the warm water.", "Exchange the temperatures.")
    if cold < wet:
        raise scope_error(
            CALC_ID,
            "the cold water is below the wet bulb temperature.",
            "No tower reaches this: check the readings of the air at the inlet.",
        )
    span = hot - cold
    if one_of(CALC_ID, v, ("water_flow", "heat_load")) == "water_flow":
        flow = v["water_flow"]
        heat = WATER_HEAT * flow * span
    else:
        heat = v["heat_load"]
        flow = heat / (WATER_HEAT * span)
    return {
        "range": span,
        "approach": cold - wet,
        "effectiveness": span / (hot - wet),
        "heat": heat,
        "water_flow_result": flow,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cooling tower: heat load, range, approach and effectiveness",
        version="1.0.0",
        summary=(
            "Cooling range, approach to the wet bulb temperature and effectiveness of a cooling tower, with the "
            "heat load from the water flow or the water flow from the heat load."
        ),
        keywords=(
            "cooling tower range",
            "cooling tower approach",
            "cooling tower efficiency",
            "cooling tower heat load",
            "circulating water flow",
            "wet bulb approach",
            "冷却塔冷幅",
            "逼近度",
            "冷却塔效率",
            "冷却塔热负荷",
            "循环水量",
        ),
        inputs=(
            HOT,
            COLD,
            Param(
                "wet_bulb",
                "Wet bulb temperature of the air that enters the tower.",
                unit="degC",
                symbol="t_wb",
                hard_min=-10.0,
                hard_max=60.0,
            ),
            Param(
                "water_flow",
                "Mass flow of the water. Give this or the heat load.",
                unit="kg/s",
                symbol="L_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            positive("heat_load", "Heat that the tower has to remove.", "kW", "Q_g", required=False),
        ),
        outputs=(
            Output("range", "Cooling range of the water.", "delta_degC", "R_w"),
            Output("approach", "Cold water above the wet bulb temperature.", "delta_degC", "A_w"),
            Output("effectiveness", "Range over the largest possible range.", "1", "η_t"),
            Output("heat", "Heat removed.", "kW", "Q"),
            Output("water_flow_result", "Mass flow of the water.", "kg/s", "L"),
        ),
        formulas=(
            "R_w = T_h − T_c",
            "A_w = T_c − t_wb",
            "η_t = R_w/(R_w + A_w)",
            "Q = 4.186·L·R_w",
        ),
        assumptions=("The water that evaporates, about one percent, is left out of the heat balance.",),
        limitations=(
            (
                "The effectiveness compares days of one tower; it does not rate the fill. For that see "
                "mechanical/N-9002."
            ),
            "The heat of a chiller plant is its cooling load and the power of its compressors.",
        ),
        sources=(
            NPTEL_TOWER,
            EGG_TOWER,
        ),
        related=(
            "mechanical/N-9002",
            "mechanical/N-9005",
            "mechanical/N-9101",
        ),
        formula=_formula,
    )
)
