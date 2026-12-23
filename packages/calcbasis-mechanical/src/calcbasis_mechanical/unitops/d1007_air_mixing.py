"""mechanical/D-1007 — adiabatic mixing of two streams of humid air."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    PRESSURE,
    PSYCHROLIB,
    WATER_HEAT,
    air_inputs,
    air_pressure,
    bisect,
    dry_air_flow,
    enthalpy,
    flow_inputs,
    humidity_from,
    relative_humidity,
    saturated_humidity,
    scope_error,
    volume,
    wet_bulb,
)

CALC_ID = "mechanical/D-1007"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "first_", pressure)
    t2, w2 = humidity_from(CALC_ID, v, "second_", pressure)
    m1 = dry_air_flow(CALC_ID, v, "first_", t1, w1, pressure)
    m2 = dry_air_flow(CALC_ID, v, "second_", t2, w2, pressure)
    x = m2 / (m1 + m2)
    w = w1 + x * (w2 - w1)
    h = enthalpy(t1, w1) + x * (enthalpy(t2, w2) - enthalpy(t1, w1))
    t = (h - 2501.0 * w) / (1.006 + 1.86 * w)
    fog = 0.0
    if w > saturated_humidity(t, pressure) * (1.0 + 1e-12):

        def surplus(x):
            top = min(saturated_humidity(x, pressure), w)
            return enthalpy(x, top) + (w - top) * WATER_HEAT * x - h

        t = bisect(surplus, t, max(t1, t2))
        if t < 0.0:
            raise scope_error(CALC_ID, "the mixture forms ice fog below 0 °C.", "Heat the cold stream first.")
        fog = w - saturated_humidity(t, pressure)
        ctx.warn("fog", "The mixture is oversaturated: water condenses as fog and wets the duct.")
    dry = w - fog
    return {
        "mixed_temperature": t,
        "mixed_humidity": dry,
        "mixed_relative_humidity": relative_humidity(t, dry, pressure),
        "mixed_wet_bulb": wet_bulb(t, dry, pressure),
        "mixed_enthalpy": h,
        "mixed_dry_air": m1 + m2,
        "mixed_volume_flow": (m1 + m2) * volume(t, dry, pressure),
        "second_share": x,
        "condensed_water": (m1 + m2) * fog,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mixing of two humid air streams",
        version="1.0.0",
        summary=(
            "Temperature and humidity of two air streams mixed without heat from outside, for example fresh air "
            "with recirculated exhaust of a dryer. Finds the fog that forms when the mixture is oversaturated."
        ),
        keywords=(
            "air mixing",
            "mixed air temperature",
            "recirculated air",
            "exhaust recirculation dryer",
            "fresh air ratio",
            "adiabatic mixing of moist air",
            "fog formation",
            "湿空气混合",
            "新风回风混合",
            "排气循环",
            "回风比",
            "混合温度",
            "结雾",
        ),
        inputs=(
            *air_inputs("first_", "first air stream", "_1"),
            *flow_inputs("first_", "first air stream", "_1"),
            *air_inputs("second_", "second air stream", "_2"),
            *flow_inputs("second_", "second air stream", "_2"),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("mixed_temperature", "Temperature of the mixture.", "degC", "t_3"),
            Output("mixed_humidity", "Water vapour in the mixture, kg per kg of dry air.", "1", "W_3"),
            Output("mixed_relative_humidity", "Relative humidity of the mixture.", "1", "φ_3"),
            Output("mixed_wet_bulb", "Wet bulb temperature of the mixture.", "degC", "t_w3"),
            Output("mixed_enthalpy", "Enthalpy of the mixture with its fog, per kg of dry air.", "kJ/kg", "h_3"),
            Output("mixed_dry_air", "Mass flow of dry air.", "kg/h", "G_3"),
            Output("mixed_volume_flow", "Volume flow of the mixture.", "m**3/h", "Q_3"),
            Output("second_share", "Share of the second stream in the dry air.", "1", "x_2"),
            Output("condensed_water", "Water that condenses as fog.", "kg/h", "m_f"),
        ),
        formulas=(
            "G_i = Q_i/v_i, x_2 = G_2/(G_1 + G_2)",
            "W_m = W_1 + x_2·(W_2 − W_1), h_3 = h_1 + x_2·(h_2 − h_1)",
            "t_3 = (h_3 − 2501·W_m)/(1.006 + 1.86·W_m), W_3 = W_m (no fog)",
            "h_3 = h(t_3, W_s(t_3)) + (W_m − W_s(t_3))·4.186·t_3, W_3 = W_s(t_3) (fog)",
            "m_f = G_3·(W_m − W_3), G_3 = G_1 + G_2",
            "Q_3 = G_3·v_3",
        ),
        assumptions=(
            ("No heat from or to the surroundings, complete mixing."),
            (
                "Pressure of the air is the same everywhere, and air and water vapour are ideal gases, as in the "
                "relations of the handbook."
            ),
            ("Liquid water carries 4.186 kJ/(kg·K) above 0 °C."),
        ),
        limitations=(("Real streams stay layered over a long way; give them a mixing section."),),
        sources=(
            ASHRAE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-1001",
            "mechanical/D-1008",
            "mechanical/D-4101",
        ),
        formula=_formula,
    )
)
