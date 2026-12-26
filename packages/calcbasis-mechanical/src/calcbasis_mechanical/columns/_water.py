"""Water in natural gas and in glycol. Temperatures in °C, pressures in kPa."""

from __future__ import annotations

import math

from calcbasis import Source

from ._common import ZERO, scope_error

SAUL = (-7.85951783, 1.84408259, -11.7866497, 22.6807411, -15.9618719, 1.80122502)
VAPOR_PRESSURE = Source(
    title="Lean Sweet Natural Gas Water Content Correlation",
    publisher="PetroSkills / John M. Campbell",
    license_status="method_cited",
    url="https://www.petroskills.com/blog/lean-sweet-natural-gas-water-content-correlation~n4520",
    note="Vapour pressure of water with the constants of Wagner and Pruss.",
)
BUKACEK = Source(
    title="The Water Content of Acid Gas and Sour Gas from 100° to 220°F and Pressures to 10,000 psia",
    publisher="J. J. Carroll, Gas Liquids Engineering",
    year=2002,
    license_status="method_cited",
    url="http://www.gasliquids.com/wp-content/uploads/2002_WaterContentAcidGasSourGas.pdf",
    note="Correlation of Bukacek for sweet gas, with its range.",
)
PSI = 6.894757293168  # kPa
WATER_PER_GAS = 453592.37 / 28316.846592  # lb per million cubic feet in mg/m³
FULL = 47484.0  # lb per million cubic feet of pure water vapour
GLYCOL_MASS, WATER_MASS = 150.17, 18.015


def vapor_pressure(t: float) -> float:
    """Vapour pressure over liquid water, kPa."""
    ratio = (t + ZERO) / 647.096
    x = 1.0 - ratio
    a = SAUL
    total = a[0] * x + a[1] * x**1.5 + a[2] * x**3 + a[3] * x**3.5 + a[4] * x**4 + a[5] * x**7.5
    return 22064.0 * math.exp(total / ratio)


def water_content(calc_id: str, t: float, p: float) -> tuple[float, float]:
    """Water in saturated sweet gas (lb per million cubic feet) and the part of an ideal gas."""
    warm, psia = 1.8 * t + 32.0, p / PSI
    if not 60.0 - 1e-6 <= warm <= 460.0 + 1e-6:
        raise scope_error(calc_id, "the correlation covers 15.6 to 237.8 °C.", "Check the temperature.")
    if not 15.0 * (1.0 - 1e-4) <= psia <= 10000.0 * (1.0 + 1e-4):
        raise scope_error(calc_id, "the correlation covers 103.4 to 68,948 kPa (absolute).", "Check the pressure.")
    ideal = FULL * vapor_pressure(t) / p
    content = ideal + 10.0 ** (6.69449 - 3083.87 / (459.6 + warm))
    if content >= 0.5 * FULL:
        raise scope_error(calc_id, "more than half of the gas is steam.", "Raise the pressure.")
    return content, ideal


def water_fraction(glycol: float) -> float:
    """Mole fraction of water in triethylene glycol with this mass fraction of glycol."""
    water = (1.0 - glycol) / WATER_MASS
    return water / (water + glycol / GLYCOL_MASS)
