"""mechanical/D-1010 — humidification of air with water or steam."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p122_water_properties import vapour_pressure
from ..piping.p123_steam_properties import saturation_state
from ._common import (
    ALTITUDE,
    ASHRAE,
    IF97,
    PRESSURE,
    PSYCHROLIB,
    WATER_HEAT,
    air_inputs,
    air_pressure,
    bisect,
    check_humidity,
    dry_air_flow,
    enthalpy,
    flow_inputs,
    humidity_from,
    one_of,
    positive,
    relative_humidity,
    saturated_humidity,
    scope_error,
    share,
    wet_bulb,
)

CALC_ID = "mechanical/D-1010"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "inlet_", pressure)
    flow = dry_air_flow(CALC_ID, v, "", t1, w1, pressure)
    steam, tw = v["medium"] == "steam", v["water_temperature"]
    if steam and tw < 100.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: saturated steam blown into air has at least about 100 °C.",
            hint="Give the temperature of the steam, or set medium to water.",
        )
    hw = saturation_state(tw + 273.15, vapour_pressure(tw) / 1000.0)["vapour"]["h"] if steam else WATER_HEAT * tw
    h1 = enthalpy(t1, w1)

    def temperature(w):
        return (h1 + (w - w1) * hw - 2501.0 * w) / (1.006 + 1.86 * w)

    def humidity(w):
        t = temperature(w)
        return relative_humidity(t, w, pressure) if t > -100.0 else float("inf")

    known = one_of(CALC_ID, v, ("water_flow", "outlet_humidity_ratio", "outlet_relative_humidity"))
    if known == "outlet_relative_humidity":
        target = v[known]
        if target < relative_humidity(t1, w1, pressure) - 1e-12:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the air is already more humid at the inlet.",
                hint="Heat the air first to lower its relative humidity, see mechanical/D-1008.",
            )
        high = w1 + 1e-4
        while humidity(high) < target and high < 100.0:
            high = w1 + 2.0 * (high - w1)
        if high >= 100.0:
            raise scope_error(CALC_ID, "the air does not reach this humidity.", "Hot steam also heats the air.")
        w2 = bisect(lambda w: humidity(w) - target, w1, high)
    elif known == "water_flow":
        w2 = w1 + v[known] / flow
    else:
        w2 = v[known]
        if w2 < w1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the outlet would hold less water than the inlet.",
                hint="Removing water is calculated in mechanical/D-1009.",
            )
    t2 = temperature(w2)
    if not -100.0 < t2 <= 200.0 or w2 > saturated_humidity(t2, pressure) * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, "the air cannot hold this much water: part of it stays liquid.", "Add less, or heat the air first."
        )
    check_humidity(CALC_ID, t2, w2, pressure)
    return {
        "added_water": flow * (w2 - w1),
        "outlet_temperature": t2,
        "outlet_humidity": w2,
        "outlet_relative_humidity_result": relative_humidity(t2, w2, pressure),
        "outlet_wet_bulb": wet_bulb(t2, w2, pressure),
        "water_enthalpy": hw,
        "dry_air": flow,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Humidification of air with water or steam",
        version="1.0.0",
        summary=(
            "Water or steam needed to bring air to a humidity, and the temperature that results. Water that "
            "evaporates cools the air, steam leaves it nearly unchanged."
        ),
        keywords=(
            "humidifier",
            "steam injection into air",
            "adiabatic humidifier",
            "water spray humidification",
            "humidify air",
            "steam humidifier capacity",
            "加湿",
            "喷蒸汽加湿",
            "喷水加湿",
            "加湿量",
            "蒸汽加湿器",
        ),
        inputs=(
            *air_inputs("inlet_", "air at the inlet", "_1"),
            *flow_inputs("", "air at the inlet", ""),
            Param(
                "medium",
                "What is added: liquid water that evaporates completely, or saturated steam.",
                kind="choice",
                choices=("water", "steam"),
                required=True,
            ),
            Param(
                "water_temperature",
                "Temperature of the water or of the saturated steam.",
                unit="degC",
                symbol="t_l",
                hard_min=0.0,
                hard_max=250.0,
            ),
            positive(
                "water_flow",
                "Water or steam added. Give one of water flow, outlet humidity ratio and outlet relative humidity.",
                "kg/h",
                "m_g",
                required=False,
            ),
            Param(
                "outlet_humidity_ratio",
                "Water wanted in the air at the outlet, kg per kg of dry air.",
                unit="1",
                symbol="W_2g",
                required=False,
                hard_min=0.0,
            ),
            share("outlet_relative_humidity", "Relative humidity wanted at the outlet.", "φ_2g", required=False),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("added_water", "Water or steam added.", "kg/h", "m_w"),
            Output("outlet_temperature", "Temperature of the air at the outlet.", "degC", "t_2"),
            Output("outlet_humidity", "Water in the air at the outlet, kg per kg of dry air.", "1", "W_2"),
            Output("outlet_relative_humidity_result", "Relative humidity at the outlet.", "1", "φ_2"),
            Output("outlet_wet_bulb", "Wet bulb temperature at the outlet.", "degC", "t_w2"),
            Output("water_enthalpy", "Enthalpy of the water or steam.", "kJ/kg", "h_l"),
            Output("dry_air", "Mass flow of dry air.", "kg/h", "G_a"),
        ),
        formulas=(
            "h_l = 4.186·t_l (water), saturated steam at t_l (steam)",
            "h_2 = h_1 + (W_2 − W_1)·h_l",
            "t_2 = (h_2 − 2501·W_2)/(1.006 + 1.86·W_2)",
            "m_w = G_a·(W_2 − W_1), G_a = Q/v_1",
            "φ_2 = p·W_2/[(0.621945 + W_2)·p_s(t_2)]",
        ),
        assumptions=(
            ("All the water evaporates into the air and no heat comes from outside."),
            (
                "Pressure of the air is the same everywhere, and air and water vapour are ideal gases, as in the "
                "relations of the handbook."
            ),
        ),
        limitations=(
            ("Spray humidifiers evaporate only part of the water they pump; the rest drains."),
            ("Leave a distance to saturation, or the duct behind the humidifier gets wet."),
        ),
        sources=(
            ASHRAE,
            PSYCHROLIB,
            IF97,
        ),
        related=(
            "mechanical/D-1001",
            "mechanical/D-1004",
            "mechanical/D-1008",
        ),
        formula=_formula,
    )
)
