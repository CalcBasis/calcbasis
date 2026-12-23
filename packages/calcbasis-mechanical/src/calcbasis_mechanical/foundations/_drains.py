"""Consolidation of clay with vertical drains (JGJ 79, 5.2)."""

from __future__ import annotations

import math

from calcbasis import CalcError

ALPHA = 8.0 / math.pi**2


def spacing_factor(ratio: float) -> float:
    """F_n without smear and well resistance, from the ratio of the served diameter to the drain diameter."""
    square = ratio * ratio
    return square / (square - 1.0) * math.log(ratio) - (3.0 * square - 1.0) / (4.0 * square)


def diameter_ratio(served: float, drain: float, calc_id: str) -> float:
    """n = d_e/d_w; a drain must be thinner than the ground it serves."""
    if served <= drain * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the drain is as wide as the ground that it serves.",
            hint="Check the drain diameter and the spacing. The ratio is usually 6 to 22.",
        )
    return served / drain


def vertical_rate(coefficient: float, path: float) -> float:
    """Rate of vertical consolidation, first term of the series."""
    return math.pi**2 * coefficient / (4.0 * path**2)


def radial_rate(coefficient: float, factor: float, served: float) -> float:
    return 8.0 * coefficient / (factor * served**2)
