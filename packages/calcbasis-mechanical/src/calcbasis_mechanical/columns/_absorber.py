"""Countercurrent absorption of one substance from a gas that may be concentrated, in mole ratios.

X and Y are moles of the substance per mole of solvent and of carrier gas. star(X) is the mole ratio of a gas in
equilibrium with a liquid of ratio X; it must rise with X.
"""

from __future__ import annotations

import math
from collections.abc import Callable

from ._common import bisect, scope_error

Curve = Callable[[float], float]


def ratio(fraction: float) -> float:
    return fraction / (1.0 - fraction)


def share(ratio: float) -> float:
    return ratio / (1.0 + ratio)


def straight(slope: float) -> Curve:
    """Equilibrium y = m·x in mole fractions, written in mole ratios."""

    def star(x: float) -> float:
        y = slope * share(x)
        return math.inf if y >= 1.0 else ratio(y)

    return star


def polyline(points: list[tuple[float, float]]) -> Curve:
    """Equilibrium through measured points, straight between them and level with nothing beyond the last one."""

    def star(x: float) -> float:
        for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
            if x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return math.inf

    return star


def inverse(star: Curve, y: float) -> float:
    high = 1e-6
    while star(high) < y and high < 1e9:
        high *= 2.0
    return bisect(lambda x: star(x) - y, 0.0, high, 100)


def smallest_ratio(calc_id: str, star: Curve, x_in: float, y_out: float, y_in: float) -> tuple[float, float]:
    """Least solvent per carrier gas, and the liquid ratio at which the operating line touches the equilibrium."""
    if star(x_in) >= y_out:
        raise scope_error(
            calc_id,
            f"the entering liquid is in equilibrium with a gas of mole ratio {star(x_in):.4g}, "
            f"which is not below the wanted {y_out:.4g}.",
            "Take a leaner liquid, a colder tower or a less demanding outlet.",
        )
    end = inverse(star, y_in)

    def slope(x: float) -> float:
        return (min(star(x), y_in) - y_out) / (x - x_in)

    count, width = 400, end - x_in
    best = max(range(1, count + 1), key=lambda i: slope(x_in + width * i / count))
    low, high = x_in + width * (best - 1) / count, x_in + width * min(best + 1, count) / count
    for _ in range(80):
        one, two = low + 0.382 * (high - low), low + 0.618 * (high - low)
        if one <= x_in or slope(one) < slope(two):
            low = one
        else:
            high = two
    x = max((0.5 * (low + high), x_in + width * best / count), key=slope)
    return slope(x), x


def ideal_stages(calc_id: str, star: Curve, line: float, x_in: float, y_out: float, y_in: float) -> float:
    """Ideal stages from the lean end; the last one is counted as a part."""
    y = y_out
    for n in range(1000):
        above = y_out + line * (inverse(star, y) - x_in)
        if above >= y_in:
            return n + (y_in - y) / (above - y)
        if above - y < 1e-12 * y_in:
            break
        y = above
    raise scope_error(calc_id, "more than 1000 ideal stages are needed.", "Take more liquid.")
