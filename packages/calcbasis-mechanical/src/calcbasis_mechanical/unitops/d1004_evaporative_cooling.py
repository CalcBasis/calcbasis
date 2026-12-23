"""mechanical/D-1004 — adiabatic humidification of air that cools along the wet bulb line."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    AIR_TEMPERATURE_RANGE,
    ALTITUDE,
    ASHRAE,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    bisect,
    dry_air_flow,
    flow_inputs,
    humidity_at_wet_bulb,
    humidity_from,
    one_of,
    relative_humidity,
    scope_error,
    share,
    wet_bulb,
)

CALC_ID = "mechanical/D-1004"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "inlet_", pressure)
    wet = wet_bulb(t1, w1, pressure)
    if wet < 0.0:
        raise scope_error(CALC_ID, "the wet bulb temperature is below 0 °C, the water would freeze.", "Heat the air.")

    def humidity(t):
        return humidity_at_wet_bulb(t, wet, pressure, ice=False)

    if one_of(CALC_ID, v, ("outlet_relative_humidity", "outlet_temperature")) == "outlet_temperature":
        t2 = v["outlet_temperature"]
        if not wet - 1e-9 <= t2 <= t1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the air can only leave between its wet bulb temperature ({wet:.4g} °C) and its inlet "
                "temperature.",
                hint="To cool it further it needs a cooler, see mechanical/D-1009.",
            )
    else:
        target = v["outlet_relative_humidity"]
        if target < relative_humidity(t1, w1, pressure) - 1e-12:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the air is already more humid at the inlet.",
                hint="Water that evaporates into the air only raises its relative humidity.",
            )
        t2 = bisect(lambda t: target - relative_humidity(t, humidity(t), pressure), wet, t1)
    w2 = max(humidity(t2), w1)
    out = {
        "saturation_temperature": wet,
        "saturation_humidity": humidity(wet),
        "outlet_temperature_result": t2,
        "outlet_humidity": w2,
        "outlet_relative_humidity_result": relative_humidity(t2, w2, pressure),
        "water_taken_up": w2 - w1,
        "effectiveness": (t1 - t2) / (t1 - wet) if t1 - wet > 1e-9 else 0.0,
    }
    if v["volume_flow"] is not None or v["dry_air_flow"] is not None:
        out["dry_air"] = dry_air_flow(CALC_ID, v, "", t1, w1, pressure)
        out["evaporated_water"] = out["dry_air"] * (w2 - w1)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Adiabatic cooling and humidification of air",
        version="1.0.0",
        summary=(
            "Air that takes up water without heat from outside, as in an adiabatic dryer or a spray cooler. It "
            "cools along its wet bulb line: outlet temperature and humidity, water taken up and the limit at "
            "saturation."
        ),
        keywords=(
            "adiabatic saturation",
            "evaporative cooling",
            "adiabatic dryer air",
            "direct evaporative cooler",
            "water pick-up of drying air",
            "saturation effectiveness",
            "绝热饱和",
            "蒸发冷却",
            "绝热增湿",
            "等焓加湿",
            "喷雾降温",
            "干燥空气吸湿量",
        ),
        inputs=(
            *air_inputs("inlet_", "air at the inlet", "_1"),
            share(
                "outlet_relative_humidity",
                "Relative humidity wanted at the outlet, 1 for saturated air. Give this or the outlet temperature.",
                "φ_2g",
                required=False,
            ),
            Param(
                "outlet_temperature",
                "Temperature of the air at the outlet.",
                unit="degC",
                symbol="t_2g",
                required=False,
                **AIR_TEMPERATURE_RANGE,
            ),
            *flow_inputs("", "air at the inlet", ""),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output(
                "saturation_temperature",
                "Adiabatic saturation temperature, the lowest the air can reach.",
                "degC",
                "t_s",
            ),
            Output(
                "saturation_humidity", "Water in the air when saturated this way, kg per kg of dry air.", "1", "W_s"
            ),
            Output("outlet_temperature_result", "Temperature at the outlet.", "degC", "t_2"),
            Output("outlet_humidity", "Water in the air at the outlet, kg per kg of dry air.", "1", "W_2"),
            Output("outlet_relative_humidity_result", "Relative humidity at the outlet.", "1", "φ_2"),
            Output("water_taken_up", "Water taken up per kg of dry air.", "1", "ΔW"),
            Output("effectiveness", "Cooling reached over the greatest possible.", "1", "ε_s"),
            Output("dry_air", "Mass flow of dry air.", "kg/h", "G_a"),
            Output("evaporated_water", "Water evaporated.", "kg/h", "m_w"),
        ),
        formulas=(
            "W(t) = [(2501 − 2.326·t_s)·W_s − 1.006·(t − t_s)]/(2501 + 1.86·t − 4.186·t_s)",
            "t_s: W(t_1) = W_1",
            "W_2 = W(t_2), or t_2 from φ(t_2, W_2) = φ_2",
            "ΔW = W_2 − W_1",
            "ε_s = (t_1 − t_2)/(t_1 − t_s)",
            "m_w = G_a·ΔW, G_a = Q/v_1",
        ),
        assumptions=(
            ("No heat comes from or goes to the surroundings, and the water enters at the wet bulb temperature."),
            (
                "Pressure of the air is the same everywhere, and air and water vapour are ideal gases, as in the "
                "relations of the handbook."
            ),
        ),
        limitations=(
            (
                "In a real dryer the solid also takes up heat and the wall loses some; use the balance of "
                "mechanical/D-4101."
            ),
            ("Water sprayed at another temperature is handled in mechanical/D-1010."),
        ),
        sources=(
            ASHRAE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-1001",
            "mechanical/D-1010",
            "mechanical/D-4101",
        ),
        formula=_formula,
    )
)
