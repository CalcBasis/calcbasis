"""Discharge coefficients that fall at low Reynolds numbers, shared by the throttle calculations.

Units: diameters and lengths mm, pressure bar, viscosity mPa·s, density kg/m³, flow L/min.
"""

from __future__ import annotations

import math

from calcbasis import Source

WU_ORIFICE = Source(
    title="An empirical discharge coefficient model for orifice flow (International Journal of Fluid Power)",
    publisher="River Publishers (D. Wu, R. Burton, G. Schoenau)",
    license_status="method_cited",
    section="Equation 3",
    url="https://journals.riverpublishers.com/index.php/IJFP/article/download/617/355/1531",
    note="Read for the basic model Cd = Cd∞·[1 − exp(−δ·√Re/Cd∞)] and for the laminar coefficient of about 0.2 of a "
    "sharp-edged orifice. The fitted curves with more constants are not used.",
)
SHORT_TUBE = Source(
    title="Impacts of short tube orifice flow and geometrical parameters on flow discharge coefficient characteristics",
    publisher="International Journal of Engineering Research & Technology",
    license_status="method_cited",
    section="Equation 1",
    url="https://www.ijert.org/research/impacts-of-short-tube-orifice-flow-and-geometrical-parameters-on-flow-discharge-"
    "coefficient-characteristics-IJERTV3IS10194.pdf",
    note="Read for the constants 1.5 and 13.74, and 2.28 and 64, and the change between the two at Re·d/L = 50. The text "
    "of the page is broken up; the form was completed from the laminar limit, where the law must become that of Hagen "
    "and Poiseuille (64·L/(d·Re)), and from the two branches meeting at 50 within 2 percent.",
)

TURBULENT_CD = 0.61
LAMINAR_COEFFICIENT = 0.2


def ideal_velocity(pressure: float, density: float) -> float:
    """Velocity √(2·Δp/ρ) in m/s."""
    return math.sqrt(2.0e5 * pressure / density)


def reynolds(velocity: float, diameter: float, viscosity: float, density: float) -> float:
    return density * velocity * diameter / viscosity


def flow_of(cd: float, diameter: float, velocity: float) -> float:
    """Flow in L/min."""
    return cd * math.pi * diameter**2 / 4.0 * velocity * 0.06


def _largest_root(rest, high: float) -> float:
    """Root of a function that is positive below and negative above it, between 0 and ``high``."""
    low = 0.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        if rest(mid) > 0.0:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def sharp_edge_cd(ideal_re: float, turbulent: float = TURBULENT_CD, laminar: float = LAMINAR_COEFFICIENT) -> float:
    """Discharge coefficient of a sharp-edged orifice; ``ideal_re`` is formed with the velocity √(2·Δp/ρ)."""
    # with s = √Re the law reads s²/ideal_re = Cd∞·(1 − exp(−δ·s/Cd∞)), which has one root above zero
    s = _largest_root(
        lambda s: -turbulent * math.expm1(-laminar * s / turbulent) * ideal_re - s * s, math.sqrt(turbulent * ideal_re)
    )
    return s * s / ideal_re


def short_tube_cd(ideal_re: float, slenderness: float) -> float:
    """Discharge coefficient of a short round hole of the length ``slenderness`` × diameter."""
    a = slenderness / ideal_re
    cd = _largest_root(lambda c: 1.0 - 1.5 * c * c - 13.74 * math.sqrt(a) * c**1.5, 1.0)
    if cd * ideal_re >= 50.0 * slenderness:
        return cd
    b = 32.0 * a
    return 1.0 / (b + math.sqrt(b * b + 2.28))
