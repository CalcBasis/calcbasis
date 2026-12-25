"""Plate fin heat sinks and air films used by the calculations of electronics cooling. SI units, temperatures in K."""

from __future__ import annotations

import math

from ._common import own, scope_error
from ._convection import (
    GRAVITY,
    air,
    free_plate,
    free_plate_small,
    gnielinski,
    smooth_friction,
    vertical_plate,
    vertical_plate_any,
)
from .h3104_laminar_duct import TABLE, _between

LAMINAR, TURBULENT = 2300.0, 4000.0


def fin_efficiency(h: float, k: float, thickness: float, height: float) -> float:
    x = height * math.sqrt(2.0 * h / (k * thickness))
    return math.tanh(x) / x if x > 1e-6 else 1.0


def upright_film(rise: float, mean: float, pressure: float, height: float) -> float:
    """Coefficient of natural convection on an upright plate with free air in front."""
    gas = air(mean, pressure)
    ra = GRAVITY / mean * rise * height**3 * gas["prandtl"] / gas["kinematic"] ** 2
    nu = vertical_plate(ra, gas["prandtl"]) if ra <= 1e9 else vertical_plate_any(ra, gas["prandtl"])
    return nu * gas["conductivity"] / height


def roof_film(rise: float, mean: float, pressure: float, size: float) -> float:
    """The same for a level plate from which the layer rises freely; size is area over perimeter."""
    gas = air(mean, pressure)
    ra = GRAVITY / mean * rise * size**3 * gas["prandtl"] / gas["kinematic"] ** 2
    nu = free_plate_small(max(ra, 1e-9), gas["prandtl"]) if ra < 1e7 else free_plate(ra, gas["prandtl"])
    return nu * gas["conductivity"] / size


def between(re: float, slow: float, fast: float) -> float:
    """Straight line in the Reynolds number between laminar and turbulent flow."""
    x = min(max((re - LAMINAR) / (TURBULENT - LAMINAR), 0.0), 1.0)
    return slow + x * (fast - slow)


def channel_nusselt(re: float, pr: float, gap: float, length: float) -> tuple[float, float]:
    """Mean Nusselt number and loss coefficient of flow that starts between two plates, both for the gap.

    re is that of twice the gap. Laminar: blend of the plate and the developed channel, fitted to a numerical solution.
    """
    x = 2.0 * length / (gap * max(re, 1e-9))  # length / (gap · Re of the gap)
    start = 0.664 * pr ** (1.0 / 3.0) * math.sqrt((1.0 + 5.6 * math.sqrt(x)) / x)
    slow = (start**4.3 + 3.7705**4.3) ** (1.0 / 4.3)
    grow = ((6.5 * math.sqrt(x)) ** -2.1 + 0.671**-2.1) ** (-1.0 / 2.1)
    slow_loss = 24.0 * x + grow
    if re <= LAMINAR:
        return slow, slow_loss
    top = max(re, TURBULENT)
    f = smooth_friction(top)
    fast = gnielinski(top, pr, f) / 2.0
    return between(re, slow, fast), between(re, slow_loss, f * length / (2.0 * gap))


CHANNEL = own(
    "Flow that starts between two plates",
    "The coefficient and the pressure loss of laminar flow blend the limits of a single plate and of developed flow. "
    "The two constants of each blend are fitted to a numerical solution of the boundary layer equations between plates, "
    "which they meet within 3 % for Prandtl numbers of 0.7 to 5.",
)


def gap_of(calc_id: str, v) -> float:
    """Gap between the fins in m."""
    gap = (v["width"] - v["fins"] * v["fin_thickness"]) / (v["fins"] - 1) / 1000.0
    if gap <= 0.0:
        raise scope_error(calc_id, "the fins fill the whole width.", "Use fewer or thinner fins.")
    return gap


def rectangle(re: float, pr: float, low: float, high: float, length: float) -> tuple[float, float]:
    """Mean Nusselt number and Darcy friction factor of a channel with the given sides and one wall temperature.

    Laminar: developed velocity, the temperature profile still grows. The limit of a short channel is the layer
    under a linear velocity profile, 1.615 = 1.5 · 2 / (9^(1/3) · Γ(4/3)).
    """
    ratio, dh = min(low, high) / max(low, high), 2.0 * low * high / (low + high)
    series = sum(math.tanh(n * math.pi / (2.0 * ratio)) / n**5 for n in range(1, 60, 2))
    product = 96.0 / ((1.0 + ratio) ** 2 * (1.0 - 192.0 * ratio / math.pi**5 * series))
    short = 1.615 * (product / 64.0 * re * pr * dh / length) ** (1.0 / 3.0)
    nu = (_between(ratio / (1.0 + ratio**2), TABLE["temperature"]) ** 3 + max(short - 0.7, 0.0) ** 3) ** (1.0 / 3.0)
    if re <= LAMINAR:
        return nu, product / re
    top = max(re, TURBULENT)
    f = smooth_friction(top)
    return between(re, nu, gnielinski(top, pr, f)), between(re, product / re, f)


DUCT_ENTRY = own(
    "Laminar flow in a rectangular channel with a growing temperature profile",
    "Joins the developed channel with the limit of a short one. Compared with a numerical solution of the energy "
    "equation for side ratios of 1 to 1/8 and Graetz numbers of 3 to 3000 it is within 5 %.",
)
