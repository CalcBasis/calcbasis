"""Ammonia in water: free share and volatility. Temperatures in °C."""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._common import R_GAS, ZERO

EPA_AMMONIA = Source(
    title="Aquatic Life Ambient Water Quality Criteria for Ammonia - Freshwater",
    publisher="U.S. Environmental Protection Agency",
    year=2013,
    license_status="method_cited",
    url=(
        "https://www.epa.gov/sites/default/files/2015-08/documents/"
        "aquatic-life-ambient-water-quality-criteria-for-ammonia-freshwater-2013.pdf"
    ),
    note="Dissociation constant after Emerson and others (1975).",
)
SANDER = Source(
    title="Henry's Law Constants: ammonia",
    publisher="R. Sander, henrys-law.org",
    license_status="method_cited",
    url="https://henrys-law.org/henry/casrn/7664-41-7",
    note="0.59 mol/(m³·Pa) at 298.15 K and 4200 K for the temperature, the value of the evaluated reviews.",
)
NITROGEN = 14.007


def dissociation(t: float) -> float:
    return 0.09018 + 2729.92 / (273.2 + t)


def free_share(t: float, ph: float) -> float:
    return 1.0 / (1.0 + 10.0 ** (dissociation(t) - ph))


def solubility(t: float) -> float:
    """mol/(m³·Pa)"""
    return 0.59 * math.exp(4200.0 * (1.0 / (t + ZERO) - 1.0 / 298.15))


def volatility(t: float) -> float:
    """Concentration of free ammonia in air over that in water."""
    return 1.0 / (solubility(t) * R_GAS * (t + ZERO))


def state() -> tuple[Param, ...]:
    return (
        Param("temperature", "Temperature of the water.", unit="degC", symbol="t", hard_min=0.0, hard_max=50.0),
        Param("ph", "pH of the water at this temperature.", symbol="pH", hard_min=4.0, hard_max=13.0),
    )
