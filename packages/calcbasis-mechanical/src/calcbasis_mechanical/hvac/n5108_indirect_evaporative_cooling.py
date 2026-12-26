"""mechanical/N-5108 — indirect and two-stage evaporative cooling."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    NPTEL_EVAPORATIVE,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    humidity_at_wet_bulb,
    humidity_from,
    relative_humidity,
    saturated_humidity,
    scope_error,
    share,
    wet_bulb,
)

CALC_ID = "mechanical/N-5108"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "supply_", pressure)
    sink = v["secondary_wet_bulb"]
    if sink is None:
        sink = wet_bulb(t1, w1, pressure)
    if sink > t1:
        raise scope_error(CALC_ID, "the second air is too humid to cool this air.", "Its wet bulb has to be lower.")
    t2 = t1 - v["indirect_effectiveness"] * (t1 - sink)
    if w1 > saturated_humidity(t2, pressure) * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "water of the cooled air would condense.", "Use mechanical/D-1009 for that case.")
    wet = wet_bulb(t2, w1, pressure)
    t3, w3 = t2, w1
    if v["direct_efficiency"] > 0.0:
        t3 = t2 - v["direct_efficiency"] * (t2 - wet)
        w3 = max(humidity_at_wet_bulb(t3, wet, pressure), w1)
    out = {
        "indirect_temperature": t2,
        "indirect_wet_bulb": wet,
        "outlet_temperature": t3,
        "outlet_humidity": w3,
        "outlet_relative_humidity": relative_humidity(t3, w3, pressure),
        "temperature_drop": t1 - t3,
    }
    if v["air_flow"] is not None:
        out["cooling"] = v["air_flow"] * (1.006 + 1.86 * w1) * (t1 - t2)
        out["direct_water"] = 3600.0 * v["air_flow"] * (w3 - w1)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Indirect and two-stage evaporative cooling of air",
        version="1.0.0",
        summary=(
            "Air cooled by the evaporation of water in a second air stream, without becoming more humid, and "
            "after a direct evaporative stage behind it: temperatures, humidity, cooling and water."
        ),
        keywords=(
            "indirect evaporative cooler",
            "two stage evaporative cooling",
            "wet bulb effectiveness",
            "evaporative air conditioner",
            "indirect direct evaporative cooling",
            "间接蒸发冷却",
            "两级蒸发冷却",
            "湿球效率",
            "蒸发冷却空调",
        ),
        inputs=(
            *air_inputs("supply_", "air to be cooled", "_1"),
            Param(
                "secondary_wet_bulb",
                "Wet bulb temperature of the air in which the water evaporates; that of the air to be cooled if left out.",
                unit="degC",
                symbol="t_w2",
                hard_min=-10.0,
                hard_max=60.0,
                required=False,
            ),
            share("indirect_effectiveness", "Wet bulb effectiveness of the indirect stage.", "ε_i"),
            share(
                "direct_efficiency",
                "Saturation efficiency of a direct stage behind it; 0 without one.",
                "ε_d",
                default=0.0,
                default_reason="no direct stage",
            ),
            Param(
                "air_flow",
                "Mass flow of the cooled air (dry air), for the cooling capacity.",
                unit="kg/s",
                symbol="m_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("indirect_temperature", "Temperature behind the indirect stage.", "degC", "t_2"),
            Output("indirect_wet_bulb", "Wet bulb temperature behind the indirect stage.", "degC", "t_wb"),
            Output("outlet_temperature", "Temperature behind the last stage.", "degC", "t_3"),
            Output("outlet_humidity", "Water behind the last stage, kg per kg of dry air.", "1", "W_3"),
            Output("outlet_relative_humidity", "Relative humidity behind the last stage.", "1", "φ_3"),
            Output("temperature_drop", "Drop of temperature over both stages.", "delta_degC", "Δt"),
            Output("cooling", "Heat taken out in the indirect stage.", "kW", "Q_i"),
            Output("direct_water", "Water evaporated in the direct stage.", "kg/h", "m_d"),
        ),
        formulas=(
            "t_2 = t_1 − ε_i·(t_1 − t_w2)",
            "t_wb = t_wb(t_2, W_1)",
            "t_3 = t_2 − ε_d·(t_2 − t_wb)",
            "W_3 = W(t_3, t_wb)",
            "Δt = t_1 − t_3",
            "Q_i = m_a·(1.006 + 1.86·W_1)·(t_1 − t_2)",
            "m_d = m_a·(W_3 − W_1)",
        ),
        assumptions=(
            "The indirect stage changes the temperature only.",
            "The direct stage follows the line of constant wet bulb temperature.",
        ),
        limitations=(
            (
                "The effectiveness depends on both air flows and comes from the maker. The lecture names values up to "
                "80 % for indirect coolers on the market."
            ),
            "Water for the second air stream and for blowdown is not included.",
            "When the surface is colder than the dew point of the air, water condenses and no result is given.",
        ),
        sources=(
            NPTEL_EVAPORATIVE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-1004",
            "mechanical/N-5001",
            "mechanical/N-5202",
        ),
        formula=_formula,
    )
)
