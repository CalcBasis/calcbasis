"""Packed columns by the equations of Billet and Schultes. SI units: m, s, kg, Pa."""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._common import positive

G = 9.80665

HANDBOOK = Source(
    title="Chemical Engineering Separations: A Handbook for Students, chapter 1.4 Absorption and Stripping",
    publisher="LibreTexts (Lamm and Jarboe)",
    license_status="method_cited",
    url=(
        "https://eng.libretexts.org/Bookshelves/Chemical_Engineering/"
        "Chemical_Engineering_Separations%3A_A_Handbook_for_Students_(Lamm_and_Jarboe)/01%3A_Chapters/"
        "1.04%3A_Absorption_and_Stripping"
    ),
    note="Equations and constants taken from here. It follows the work of R. Billet and M. Schultes.",
)


def holdup(velocity: float, density: float, viscosity: float, area: float, constant: float) -> tuple[float, ...]:
    """Liquid share of the bed below loading, Reynolds and Froude number and wetted share of the surface."""
    reynolds = velocity * density / (area * viscosity)
    froude = velocity**2 * area / G
    if reynolds < 5.0:
        wetted = constant * reynolds**0.15 * froude**0.1
    else:
        wetted = 0.85 * constant * reynolds**0.25 * froude**0.1
    return (12.0 * froude / reynolds) ** (1.0 / 3.0) * wetted ** (2.0 / 3.0), reynolds, froude, wetted


def packing(*, holdup_constant: bool = True) -> tuple[Param, ...]:
    rows = (
        positive("packing_area", "Surface of the dry packing per volume, from the maker.", "1/m", "a", hard_max=2000.0),
        Param(
            "void_share",
            "Free volume of the dry packing over the whole volume, from the maker.",
            unit="1",
            symbol="ε",
            hard_min=0.2,
            hard_max=0.995,
        ),
    )
    if holdup_constant:
        rows += (positive("holdup_constant", "Constant of the packing for the hold-up.", "1", "C_h", hard_max=10.0),)
    return rows


def flows() -> tuple[Param, ...]:
    return (
        positive("gas_flow", "Gas flow.", "kg/h", "m_V"),
        positive("liquid_flow", "Liquid flow.", "kg/h", "m_L"),
        *gas(),
        *liquid(),
    )


def gas() -> tuple[Param, ...]:
    return (
        positive("gas_density", "Density of the gas.", "kg/m**3", "ρ_V"),
        positive("gas_viscosity", "Dynamic viscosity of the gas.", "mPa*s", "μ_V"),
    )


def liquid() -> tuple[Param, ...]:
    return (
        positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
        positive("liquid_viscosity", "Dynamic viscosity of the liquid.", "mPa*s", "μ_L"),
    )


def velocity(flow: float, density: float, diameter: float) -> float:
    """kg/h, kg/m³ and mm to m/s over the empty column."""
    return flow / 3600.0 / density / (math.pi * (diameter / 1000.0) ** 2 / 4.0)
