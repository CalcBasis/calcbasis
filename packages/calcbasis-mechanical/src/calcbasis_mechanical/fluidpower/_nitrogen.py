"""Nitrogen as a real gas: Benedict-Webb-Rubin equation of state.

Units: pressure kPa (absolute), molar volume m³/kmol, temperature K, entropy kJ/(kmol·K).
"""

from __future__ import annotations

import math

from calcbasis import Source

R = 8.314462618
M_N2 = 28.0134
"""Molar mass of nitrogen, kg/kmol."""
A0, B0, C0 = 106.73, 0.04074, 8.164e5
A, B, C = 2.54, 0.002328, 7.379e4
ALPHA, GAMMA = 1.272e-4, 0.0053
LEAST_VOLUME = M_N2 / (2.5 * 311.6)
"""Molar volume at 2.5 times the critical density, the limit of the equation."""

AAU_BWR = Source(
    title="Master thesis on hydraulic accumulators with a comparison of gas models",
    publisher="Aalborg University",
    license_status="method_cited",
    section="7.1.5 Benedict-Webb-Rubin, table 7.2",
    url="https://projekter.aau.dk/projekter/files/19261943/Master_thises_-_final.pdf",
    note="Read for the equation, the constants for nitrogen and the limit of 2.5 times the critical density "
    "(311.6 kg/m³). The authors could not confirm the constants elsewhere; here they were compared with the NASA "
    "tables below and agree within 1 % in density from 200 to 400 K and up to 400 atm.",
)
NASA_NITROGEN = Source(
    title="Thermodynamic properties of oxygen and nitrogen (NASA CR-128525, 1972)",
    publisher="University of Idaho for NASA (R. B. Stewart, R. T. Jacobsen, A. F. Myers)",
    license_status="public_domain",
    year=1972,
    section="VI. Summary tables of thermodynamic properties for nitrogen",
    url="https://ntrs.nasa.gov/citations/19720022482",
    note="Read for the density and the entropy at 200, 300 and 400 K from 1 to 1000 atm, which are used to check the "
    "equation.",
)


def gas_pressure(volume: float, temperature: float) -> float:
    rt, u = R * temperature, 1.0 / volume**2
    return (
        rt / volume
        + (B0 * rt - A0 - C0 / temperature**2) * u
        + (B * rt - A) * u / volume
        + A * ALPHA * u**3
        + C * u / (volume * temperature**2) * (1.0 + GAMMA * u) * math.exp(-GAMMA * u)
    )


def gas_volume(pressure: float, temperature: float) -> float | None:
    """Molar volume, or None where the gas would be denser than the equation allows."""
    low, high = LEAST_VOLUME, 4.0 * R * temperature / pressure
    if gas_pressure(low, temperature) < pressure:
        return None
    for _ in range(200):
        middle = math.sqrt(low * high)
        if gas_pressure(middle, temperature) > pressure:
            low = middle
        else:
            high = middle
        if high / low < 1.0 + 1e-14:
            break
    return math.sqrt(low * high)


def gas_entropy(volume: float, temperature: float) -> float:
    """Entropy apart from a constant, with 5/2·R as heat capacity of the thin gas at constant volume."""
    u = 1.0 / volume**2
    decay = math.exp(-GAMMA * u)
    return (
        2.5 * R * math.log(temperature)
        + R * math.log(volume)
        - (B0 * R + 2.0 * C0 / temperature**3) / volume
        - B * R * u / 2.0
        + C / temperature**3 * (2.0 - 2.0 * decay - GAMMA * u * decay) / GAMMA
    )
