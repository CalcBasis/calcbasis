"""mechanical/D-2007 — evaporation from a free water surface."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    IF97,
    PRESSURE,
    PSYCHROLIB,
    WATER_SURFACE,
    air_inputs,
    air_pressure,
    humidity_from,
    latent_heat,
    positive,
    saturated_humidity,
    scope_error,
)

CALC_ID = "mechanical/D-2007"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t, w = humidity_from(CALC_ID, v, "air_", pressure)
    surface = saturated_humidity(v["water_temperature"], pressure)
    if surface <= w:
        raise scope_error(
            CALC_ID,
            "the air holds more water than air saturated at the water surface, so vapour condenses on the water.",
            "Use warmer water or drier air.",
        )
    if v["air_speed"] > 5.0:
        ctx.warn("wind", "The relation is meant for indoor air and light wind, not for strong wind.")
    factor = 25.0 + 19.0 * v["air_speed"]
    rate = factor * (surface - w)  # kg/(m²·h)
    flow = rate * v["water_area"]
    heat = latent_heat(v["water_temperature"])
    return {
        "evaporation_rate": rate,
        "water_evaporated": flow,
        "water_per_day": 24.0 * flow,
        "depth_per_day": 24.0 * rate,
        "heat_loss": flow * heat / 3600.0,
        "surface_humidity": surface,
        "humidity_driving_force": surface - w,
        "evaporation_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Evaporation from a pool or an open tank",
        version="1.0.0",
        summary=(
            "Water that evaporates from the free surface of a pool, tank or basin into moving air, with the heat "
            "this takes from the water."
        ),
        keywords=(
            "swimming pool evaporation",
            "open tank evaporation rate",
            "free water surface",
            "pool dehumidifier load",
            "water loss of a basin",
            "水面蒸发",
            "泳池蒸发量",
            "敞口水槽",
            "水池失水量",
        ),
        inputs=(
            positive("water_area", "Free surface of the water.", "m**2", "A"),
            Param(
                "water_temperature",
                "Temperature of the water surface.",
                unit="degC",
                symbol="t_s",
                hard_min=0.01,
                hard_max=90.0,
            ),
            *air_inputs("air_", "air above the water", "_a"),
            PRESSURE,
            ALTITUDE,
            Param(
                "air_speed", "Speed of the air over the surface.", unit="m/s", symbol="v_a", hard_min=0.0, hard_max=20.0
            ),
        ),
        outputs=(
            Output("evaporation_rate", "Water evaporated per area and hour.", "kg/(m**2*hour)", "m_A"),
            Output("water_evaporated", "Water evaporated.", "kg/h", "m_v"),
            Output("water_per_day", "Water evaporated in 24 hours.", "kg/day", "m_d"),
            Output("depth_per_day", "Fall of the water level in 24 hours.", "mm/day", "h_d"),
            Output("heat_loss", "Heat that the evaporation takes.", "kW", "q"),
            Output("surface_humidity", "Humidity ratio of air saturated at the temperature of the water.", "1", "W_s"),
            Output("humidity_driving_force", "Difference of the humidity ratios.", "1", "ΔW"),
            Output("evaporation_factor", "Evaporation coefficient.", "kg/(m**2*hour)", "f_e"),
        ),
        formulas=(
            "f_e = 25 + 19·v_a",
            "W_s = 0.621945·p_s(t_s)/[p − p_s(t_s)], ΔW = W_s − W_a",
            "m_A = f_e·ΔW, m_v = m_A·A",
            "m_d = 24·m_v, h_d = 24·m_A",
            "q = m_v·r(t_s)/3600",
        ),
        assumptions=(
            ("A calm surface without swimmers, spray or waves."),
            ("One kilogram of water per square metre is a depth of one millimetre."),
        ),
        limitations=(
            (
                "The relation is a simple empirical fit without a stated accuracy. Bathers and water features can "
                "raise the evaporation several times."
            ),
            ("For a solar pond with brine use mechanical/D-2008."),
        ),
        sources=(
            WATER_SURFACE,
            ASHRAE,
            PSYCHROLIB,
            IF97,
        ),
        related=(
            "mechanical/D-2008",
            "mechanical/D-1001",
            "mechanical/D-1009",
            "mechanical/D-4001",
        ),
        formula=_formula,
    )
)
