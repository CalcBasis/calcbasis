"""Shared sources and relations of ice and of freezing and thawing ground.

A freezing index is a sum of degrees below 0 °C times time; the formulas take it in K·day.
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._common import _ahtt, own, positive
from ._transient import erfcx

LATENT_WATER = 333.3  # kJ/kg
HEAT_WATER, HEAT_ICE = 4220.0, 2100.0  # J/(kg·K) at 0 °C
DAY = 86400.0

AHTT_ICE = _ahtt(
    "Tables A.2 and A.3 and problem 8.39",
    "Read for ice at 0 °C (917 kg/m³, 2100 J/(kg·K), 2.215 W/(m·K)), for the specific heat of water at 0 °C "
    "(4220 J/(kg·K)) and for the latent heat of fusion of ice (333.3 kJ/kg).",
)
UFC_COLD = Source(
    title="UFC 3-130-05 Arctic and Subarctic Utilities, 31 July 2026",
    publisher="U.S. Department of Defense, Unified Facilities Criteria",
    year=2026,
    license_status="method_cited",
    section="Sections 12-8.1.1 and 12-8.1.2",
    url="https://digital.wbdg.org/criteria/f1c6fdc5-b28e-4984-9c5e-b8330047b4e4/latest",
    note="Read for the choice of method: it names the Stefan solution with and without empirical coefficients, the "
    "modified Berggren equation and the solution for several layers, says that they mostly overestimate the depth, and "
    "warns of the effect of snow. The equations themselves were moved to a supplement that could not be read, so they "
    "are derived here.",
)
BERGGREN = own(
    "Depth of freezing with a step of the surface temperature",
    "The factor λ is computed from the exact solution of F. Neumann for equal properties of frozen and thawed ground, "
    "with the mean surface temperature of the season as the step; this is the modified Berggren method. No chart is "
    "read.",
)

SOLID_HEAT = positive("solid_specific_heat", "Specific heat of the dry solids of the ground.", "J/(kg*K)", "c_s")
INDEX = positive("surface_index", "Freezing or thawing index of the ground surface, not of the air.", "K*day", "I_s")
DURATION = Param(
    "duration",
    "Length of the freezing or thawing season.",
    unit="day",
    symbol="τ",
    hard_min=1.0,
    hard_max=366.0,
)
GROUND_OFFSET = Param(
    "ground_offset",
    "How far the mean yearly temperature of the ground lies on the other side of 0 °C.",
    unit="delta_degC",
    symbol="Δt_0",
    hard_min=0.0,
    hard_max=40.0,
)


def soil(dry_density: float, water: float, solid_heat: float) -> tuple[float, float]:
    """Latent heat in J/m³ and mean heat capacity of frozen and thawed ground in J/(m³·K)."""
    latent = dry_density * water * LATENT_WATER * 1000.0
    return latent, dry_density * (solid_heat + water * (HEAT_WATER + HEAT_ICE) / 2.0)


def depth_factor(ratio: float, fusion: float) -> float:
    """λ of the modified Berggren equation from the thermal ratio α and the fusion parameter μ."""
    if fusion < 1e-9 and ratio * math.sqrt(fusion) < 1e-6:
        return 1.0

    def balance(z):
        # Neumann's condition times exp(-z²), which keeps large z finite
        return math.exp(-z * z) - math.erf(z) * (ratio / erfcx(z) + math.sqrt(math.pi) * z / fusion)

    low, high = 0.0, math.sqrt(fusion / 2.0)  # λ never exceeds 1
    for _ in range(80):
        middle = (low + high) / 2.0
        low, high = (middle, high) if balance(middle) > 0.0 else (low, middle)
    return (low + high) / 2.0 * math.sqrt(2.0 / fusion)


def need(calc_id: str, given, text: str, hint: str) -> None:
    if not given:
        raise CalcError("missing_input", f"{calc_id}: {text}", hint=hint)
