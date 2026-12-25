"""Efficiency of fins whose section tapers to a point, and the best size of a fin."""

from __future__ import annotations

import math

from ._common import _ahtt, own

AHTT_TAPER = _ahtt(
    "Section 4.5, equations 4.59 to 4.61, figure 4.13",
    "Read for the equation of a fin whose section changes and its solution for the triangular fin.",
)
TAPER = own(
    "Heat balance of fins with a changing section and their best size",
    "The triangular, parabolic and conical fins follow from the heat balance of a slice; the best size from the "
    "derivative of the heat flow at constant volume. Checked against numerical solutions of the same balance.",
)


def bessel_ratio(order: int, x: float) -> float:
    """I_order(x)/I_(order-1)(x) by its continued fraction."""
    value = 0.0
    for n in range(order + 60 + int(2.0 * x), order - 1, -1):
        value = 1.0 / (2.0 * n / x + value)
    return value


def inverse_i0(x: float) -> float:
    """1/I_0(x)."""
    term = total = 1.0
    n = 1
    while term > 1e-17 * total:
        term *= (x / (2.0 * n)) ** 2
        total += term
        n += 1
    return 1.0 / total


def profile(shape: str, x: float) -> tuple[float, float]:
    """Efficiency, and tip excess over base excess, for the fin parameter m·L."""
    if shape in ("straight", "pin"):
        return math.tanh(x) / x, 1.0 / math.cosh(x)
    if shape == "parabolic":
        return 2.0 / (1.0 + math.sqrt(1.0 + 4.0 * x * x)), 0.0
    first = bessel_ratio(1, 2.0 * x)
    if shape == "triangular":
        return first / x, inverse_i0(2.0 * x)
    return 2.0 * bessel_ratio(2, 2.0 * x) / x, x * inverse_i0(2.0 * x) / first


def best_parameter(shape: str) -> float:
    """Fin parameter of the fin that gives off the most heat for its volume.

    At constant volume the thickness goes with x^(-2/3), or x^(-2/5) for a pin, and the heat flow with
    thickness^(1/2), or thickness^(3/2), times efficiency·x: the exponent of x is 1/3 or 3/5 less.
    """
    power = 0.4 if shape == "pin" else 2.0 / 3.0
    low, high = 0.1, 5.0

    def slope(x: float) -> float:
        up, down = (math.log(profile(shape, x * f)[0] * (x * f) ** power) for f in (1.0 + 1e-5, 1.0 - 1e-5))
        return up - down

    for _ in range(60):
        x = (low + high) / 2.0
        low, high = (x, high) if slope(x) > 0.0 else (low, x)
    return (low + high) / 2.0
