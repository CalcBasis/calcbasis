"""mechanical/N-9006 — outlet air of a cooling tower."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EGG_TOWER_SIZING, WATER_HEAT, saturated_enthalpy, saturated_humidity, scope_error, volume
from ._tower import AIR, COLD, HOT, check_water, inlet_air

CALC_ID = "mechanical/N-9006"


def _formula(v, ctx):
    hot, cold, water = v["hot_water_temperature"], v["cold_water_temperature"], v["water_flow"]
    t1, w1, h1, pressure = inlet_air(CALC_ID, v, ctx)
    check_water(CALC_ID, hot, cold, h1, pressure)
    outlet = v["outlet_temperature"] if v["outlet_temperature"] is not None else 0.5 * (hot + cold)
    h2 = saturated_enthalpy(outlet, pressure)
    if h2 <= h1:
        raise scope_error(
            CALC_ID,
            "the air would leave with less enthalpy than it entered with.",
            "The outlet air has to be warmer or wetter than the air that enters.",
        )
    w2 = saturated_humidity(outlet, pressure)
    ratio = (h2 - h1) / (WATER_HEAT * (hot - cold))
    air = water / ratio
    if outlet > hot:
        ctx.warn(
            "warmer_than_water",
            "The air would leave warmer than the water that enters, which a counterflow tower cannot do.",
        )
    evaporation = air * (w2 - w1)
    return {
        "outlet_temperature_result": outlet,
        "outlet_enthalpy": h2,
        "outlet_humidity": w2,
        "inlet_enthalpy": h1,
        "water_air_ratio": ratio,
        "air_mass_flow": air,
        "inlet_volume": 3600.0 * air * volume(t1, w1, pressure),
        "outlet_volume": 3600.0 * air * volume(outlet, w2, pressure),
        "evaporation": evaporation,
        "evaporation_share": evaporation / water,
        "heat_load": 1000.0 * water * WATER_HEAT * (hot - cold),
        "range": hot - cold,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Outlet air of a cooling tower and the air flow from the rule of thumb",
        version="1.0.0",
        summary=(
            "State of the air that leaves a cooling tower with the rule of thumb that puts the outlet air "
            "temperature at the mean of the two water temperatures: the ratio of water to air that follows from "
            "the energy balance, the air flow, the humidity and volume of the exit air and the water that "
            "evaporates."
        ),
        keywords=(
            "cooling tower outlet air",
            "exit air state",
            "water to air ratio",
            "rule of thumb tower design",
            "saturated exit air",
            "tower energy balance",
            "冷却塔出口空气",
            "出塔空气状态",
            "气水比",
            "饱和出风",
            "蒸发量",
        ),
        inputs=(
            HOT,
            COLD,
            Param(
                "water_flow",
                "Mass flow of water through the tower.",
                unit="kg/s",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            *AIR,
            Param(
                "outlet_temperature",
                "Temperature of the air that leaves, when it is known. Left out, the rule of thumb takes the mean of the two water temperatures.",
                unit="degC",
                symbol="t_2",
                hard_min=-10.0,
                hard_max=90.0,
                required=False,
            ),
        ),
        outputs=(
            Output("outlet_temperature_result", "Temperature of the air that leaves.", "degC", "t_2"),
            Output(
                "outlet_enthalpy", "Enthalpy of the air that leaves, saturated at that temperature.", "kJ/kg", "h_2"
            ),
            Output("outlet_humidity", "Humidity ratio of the air that leaves.", "1", "W_2"),
            Output("inlet_enthalpy", "Enthalpy of the air that enters.", "kJ/kg", "h_1"),
            Output("water_air_ratio", "Mass flow of water over mass flow of dry air (L/G).", "1", "λ"),
            Output("air_mass_flow", "Mass flow of dry air.", "kg/s", "G"),
            Output("inlet_volume", "Volume flow of the air that enters.", "m**3/h", "V_1"),
            Output("outlet_volume", "Volume flow of the air that leaves.", "m**3/h", "V_2"),
            Output("evaporation", "Water that evaporates, from the balance of the air stream.", "kg/s", "E"),
            Output("evaporation_share", "Water that evaporates over the water that flows.", "1", "e"),
            Output("heat_load", "Heat the tower rejects.", "W", "Q"),
            Output("range", "Range: how far the water is cooled.", "delta_degC", "R"),
        ),
        formulas=(
            "t_2 = (T_h + T_c)/2 when it is not given",
            "h_2 = h_sat(t_2), W_2 = W_sat(t_2)",
            "λ = L/G = (h_2 − h_1)/[c_w·(T_h − T_c)]",
            "E = G·(W_2 − W_1)",
            "Q = L·c_w·(T_h − T_c)",
        ),
        assumptions=(
            "The air leaves saturated at its temperature, as the report says it usually does.",
            (
                "The water that evaporates is small enough that the water flow is taken as constant in the energy "
                "balance."
            ),
            "The enthalpy of the make-up water is left out of the balance, as the report does.",
        ),
        limitations=(
            (
                "The rule of thumb for the outlet air temperature is a first guess for a design. The report says it "
                "puts the air flow within about ±10 % of the best design."
            ),
            (
                "The air can leave with a mist of droplets, which carries more heat than the saturated state; then "
                "the real air flow is smaller."
            ),
            (
                "Whether the tower can really cool the water this far is a question for the tower characteristic: use "
                "mechanical/N-9002 and mechanical/N-9005."
            ),
            (
                "The report works in pounds and degrees Fahrenheit. The relations are the same in any coherent units, "
                "and that is how they are used here."
            ),
        ),
        sources=(EGG_TOWER_SIZING,),
        related=(
            "mechanical/N-9001",
            "mechanical/N-9002",
            "mechanical/N-9003",
            "mechanical/N-9007",
            "mechanical/N-9101",
        ),
        formula=_formula,
    )
)
