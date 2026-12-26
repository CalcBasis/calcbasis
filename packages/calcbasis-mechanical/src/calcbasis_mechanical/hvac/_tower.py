"""Counterflow cooling tower after Merkel: driving force and tower characteristic."""

from __future__ import annotations

import math

from calcbasis import Param

from ._common import (
    ALTITUDE,
    PRESSURE,
    WATER_HEAT,
    air_inputs,
    air_pressure,
    enthalpy,
    humidity_from,
    saturated_enthalpy,
    scope_error,
)

STEPS = 200
CHEBYSHEV = (0.1, 0.4, 0.6, 0.9)  # places of the four-point rule, rounded as usual

HOT = Param(
    "hot_water_temperature",
    "Temperature of the warm water that enters the tower.",
    unit="degC",
    symbol="T_h",
    hard_min=0.0,
    hard_max=90.0,
    range_reason="near the boiling point the evaporated water is no longer small",
)
COLD = Param(
    "cold_water_temperature",
    "Temperature of the cooled water that leaves the tower.",
    unit="degC",
    symbol="T_c",
    hard_min=0.0,
    hard_max=90.0,
)
AIR = (*air_inputs("air_", "air that enters the tower", "_1"), PRESSURE, ALTITUDE)
RATIO = Param(
    "water_air_ratio",
    "Mass flow of water over the mass flow of dry air (L/G).",
    unit="1",
    symbol="λ",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def inlet_air(calc_id: str, v, ctx) -> tuple[float, float, float, float]:
    """Temperature, humidity and enthalpy of the entering air, and the pressure."""
    pressure = air_pressure(calc_id, v, ctx)
    t, w = humidity_from(calc_id, v, "air_", pressure)
    return t, w, enthalpy(t, w), pressure


def check_water(calc_id: str, hot: float, cold: float, h1: float, pressure: float) -> None:
    if cold >= hot:
        raise scope_error(calc_id, "the cold water is not colder than the warm water.", "Exchange the temperatures.")
    if saturated_enthalpy(cold, pressure) <= h1:
        raise scope_error(
            calc_id,
            "the cold water would be at or below the wet bulb temperature of the air.",
            "A tower cools water only to a few degrees above the wet bulb temperature.",
        )


def driving_force(hot: float, cold: float, h1: float, ratio: float, pressure: float) -> list[float]:
    """Enthalpy of saturated air at the water temperature minus that of the air, at even steps of the water."""
    step = (hot - cold) / STEPS
    return [
        saturated_enthalpy(cold + i * step, pressure) - h1 - ratio * WATER_HEAT * i * step for i in range(STEPS + 1)
    ]


def characteristic(hot: float, cold: float, h1: float, ratio: float, pressure: float) -> float:
    """Merkel number by Simpson's rule; infinite when the operating line touches the saturation curve."""
    force = driving_force(hot, cold, h1, ratio, pressure)
    if min(force) <= 1e-9:
        return math.inf
    total = sum((1.0 if i in (0, STEPS) else 4.0 if i % 2 else 2.0) / f for i, f in enumerate(force))
    return WATER_HEAT * (hot - cold) / STEPS / 3.0 * total


def crossing(calc_id: str):
    return scope_error(
        calc_id,
        "the air would be saturated before it leaves: this flow of air cannot cool the water that far.",
        "Take more air, see the least flow in mechanical/N-9003.",
    )
