"""Shared sources and relations of the calculations of thermal radiation."""

from __future__ import annotations

from calcbasis import Param, Source

from ..piping.p801_bare_pipe_heat_loss import STEFAN_BOLTZMANN as SIGMA
from ._common import _ahtt

ZERO = 273.15

AHTT_ENCLOSURE = _ahtt(
    "Section 10.4, equations 10.19 to 10.45, examples 10.5 to 10.10",
    "Read for the surface and space resistances, radiation shields, the insulated wall and the enclosure of several "
    "grey surfaces; the numbers of the examples are used as verification cases.",
)
AHTT_VIEW = _ahtt(
    "Section 10.3, equations 10.12 and 10.15, tables 10.2 and 10.3, examples 10.2 to 10.4",
    "Read for the view factors, their sum and their reciprocity; the numbers of the examples are used as "
    "verification cases.",
)
AHTT_SKY = _ahtt(
    "Section 10.6, equation 10.59, table 10.5, example 10.12",
    "Read for the balance of a sunlit surface and for the temperature of the clear sky after Berdahl and Martin "
    "(1984); the numbers of the example are used as verification cases.",
)


def emissivity(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(
        name, description, unit="1", symbol=symbol, hard_min=0.0, hard_min_exclusive=True, hard_max=1.0, **kwargs
    )


def emissive_power(t: float) -> float:
    """σ·T⁴ in W/m² of a temperature in °C."""
    return SIGMA * (t + ZERO) ** 4


def temperature_of(power: float) -> float:
    """Temperature in °C of a black surface that emits this power in W/m²."""
    return (max(power, 0.0) / SIGMA) ** 0.25 - ZERO


def nasa_radiation(section: str, note: str) -> Source:
    return Source(
        title="NASA SP-164, Thermal Radiation Heat Transfer, volume II: radiation exchange between surfaces and in enclosures",
        publisher="J. R. Howell and R. Siegel, NASA Lewis Research Center",
        year=1969,
        license_status="public_domain",
        section=section,
        url="https://ntrs.nasa.gov/api/citations/19690020939/downloads/19690020939.pdf",
        note=note,
    )
