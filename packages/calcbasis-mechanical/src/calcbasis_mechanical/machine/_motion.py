"""Shared inputs, sources and helpers of the flywheel and drive selection calculations (M-73xx)."""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._drive import positive

G = 9.80665
RPM = math.pi / 30.0

DENSITY = positive(
    "density", "Density.", "kg/m**3", "ρ", required=False, default=7850.0, default_reason="steel"
)  # fmt: skip
POISSON = Param(
    "poisson_ratio",
    "Poisson's ratio.",
    symbol="ν",
    default=0.3,
    default_reason="steel",
    hard_min=0.0,
    hard_max=0.5,
)
DISC = Source(
    title="Spinning disc of constant thickness (theory of elasticity)",
    license_status="public_domain",
    note="Balance of a ring element with centrifugal force, compatibility and Hooke's law in plane stress. The result for a "
    "disc with and without a bore was checked against a numerical solution of the differential equation.",
)


def efficiency(name: str = "efficiency", text: str = "Efficiency of the drive.", symbol: str = "η") -> Param:
    return Param(
        name,
        text,
        symbol=symbol,
        default=1.0,
        default_reason="no losses",
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=1.0,
    )


def disc_stress(density: float, speed: float, nu: float, outer: float, inner: float, r: float) -> tuple[float, float]:
    """Radial and tangential stress in MPa at radius r of a flat spinning disc; radii in mm, speed in rad/s."""
    load = density * speed**2 * 1e-12 / 8.0
    ratio = 0.0 if inner == 0.0 else (outer * inner / r) ** 2
    base = (3.0 + nu) * (outer**2 + inner**2)
    radial = load * (base - (3.0 + nu) * (ratio + r**2))
    tangential = load * (base + (3.0 + nu) * ratio - (1.0 + 3.0 * nu) * r**2)
    return radial, tangential
