"""Smoke layer of a fire after GB 51251-2017, clauses 4.6.11 to 4.6.13, and flow through gaps: shared by the smoke control calculations."""

from __future__ import annotations

import math

from calcbasis import Param

from ._common import GRAVITY, ZERO, scope_error

AIR_HEAT = 1.01  # kJ/(kg·K), clause 4.6.12
AIR_DENSITY = 1.2  # kg/m³ at 20 °C, clause 4.6.13
STANDARD = 293.15  # K, temperature of that density
SMOKE_FACTOR = {"mechanical": 1.0, "natural": 0.5}  # K of clause 4.6.12
HIGHEST_RISE = 1000.0  # K, above this the layer would be flame

FIRE = Param(
    "heat_release",
    "Heat release rate of the fire.",
    unit="kW",
    symbol="Q",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_min=250.0,
    soft_max=50000.0,
    range_reason="design fires have about 1 to 20 MW",
)
CONVECTIVE = Param(
    "convective_fraction",
    "Share of the heat that rises with the smoke.",
    symbol="χ_c",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
    default=0.7,
    default_reason="value of the standard",
)
EXHAUST = Param(
    "exhaust",
    "How the smoke leaves: by fans or by vents.",
    kind="choice",
    choices=("mechanical", "natural"),
    default="mechanical",
    default_reason="exhaust with fans",
)
AMBIENT = Param(
    "ambient_temperature",
    "Temperature of the air around the fire.",
    unit="degC",
    symbol="t_0",
    hard_min=-40.0,
    hard_max=60.0,
    default=20.0,
    default_reason="value of the standard",
)


def axisymmetric(convective: float, height: float) -> tuple[float, float]:
    """Mass flow in kg/s and limiting height of the flames in m."""
    limit = 0.166 * convective**0.4
    if height > limit:
        return 0.071 * convective ** (1 / 3) * height ** (5 / 3) + 0.0018 * convective, limit
    return 0.032 * convective**0.6 * height, limit


def density(ambient: float) -> float:
    return AIR_DENSITY * STANDARD / (ambient + ZERO)


def layer(calc_id: str, ctx, mass_flow: float, convective: float, exhaust: str, ambient: float) -> dict[str, float]:
    """Temperature and volume flow of the smoke."""
    rise = SMOKE_FACTOR[exhaust] * convective / (mass_flow * AIR_HEAT)
    if rise > HIGHEST_RISE:
        raise scope_error(
            calc_id,
            f"the smoke would be {rise:.0f} K warmer than the air: the plume is too short.",
            "The layer reaches down to the fire. Raise the bottom of the smoke layer.",
        )
    if rise < 15.0:
        ctx.warn(
            "cold_smoke",
            "The smoke is less than 15 K warmer than the air. It no longer floats and cannot be "
            "drawn off reliably (clause 4.6.8): lower the bottom of the smoke layer.",
        )
    kelvin = ambient + ZERO
    return {
        "temperature_rise": rise,
        "smoke_temperature": ambient + rise,
        "volume_flow": 3600.0 * mass_flow * (kelvin + rise) / (density(ambient) * kelvin),
    }


COEFFICIENT = Param(
    "flow_coefficient",
    "Flow coefficient of gaps and openings.",
    symbol="C",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
    soft_min=0.6,
    soft_max=0.7,
    range_reason="0.6 to 0.7 after NBS Handbook 141",
    default=0.65,
    default_reason="value of NBS Handbook 141",
)
AIR = Param(
    "air_density",
    "Density of the air.",
    unit="kg/m**3",
    symbol="ρ",
    hard_min=0.3,
    hard_max=2.0,
    default=1.2,
    default_reason="air at 20 °C at sea level",
)
PRESSURE = Param(
    "atmospheric_pressure",
    "Atmospheric pressure.",
    unit="kPa",
    symbol="p_a",
    hard_min=50.0,
    hard_max=110.0,
    default=101.325,
    default_reason="sea level",
)
AIR_GAS = 287.0  # J/(kg·K), value of the NIST reports


def gap_flow(coefficient: float, area: float, pressure: float, density: float) -> float:
    """Volume flow in m³/s through gaps, equation 2.5 of NBS Handbook 141."""
    return coefficient * area * math.sqrt(2.0 * pressure / density)


def column(cold: float, warm: float, pressure: float) -> float:
    """Pressure gradient in Pa/m between air columns at two temperatures in °C, equation 4.5 of NBS Handbook 141."""
    return GRAVITY * 1000.0 * pressure / AIR_GAS * (1.0 / (cold + ZERO) - 1.0 / (warm + ZERO))


def series(*areas: float) -> float:
    """Effective area of gaps one behind the other, equation 2.15 of NBS Handbook 141."""
    return 1.0 / math.hypot(*(1.0 / area for area in areas))
