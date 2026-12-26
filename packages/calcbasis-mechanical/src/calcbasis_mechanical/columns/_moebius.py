"""Number of ideal stages between two liquids along a straight operating line, without stepping."""

from __future__ import annotations

import math

from ._common import scope_error


def stages_between(calc_id: str, a: float, slope: float, start: float, x0: float, x1: float) -> float:
    """Stages from liquid x0 down to x1 for the vapour y = slope·x + start and a constant relative volatility a.

    One stage maps x to a ratio of two linear functions of x. With its two fixed points k and l the ratio
    (x − k)/(x − l) changes by the same factor on every stage.
    """
    p, r, s = slope, (1.0 - a) * slope, a - (a - 1.0) * start
    half = (s - p) / 2.0
    root = half * half + r * start
    if root <= 0.0 or x0 <= x1:
        raise scope_error(calc_id, "the operating line does not reach this content.", "Raise the vapour flow.")
    size = -r
    k = (half - math.sqrt(root)) / size
    m = (half + math.sqrt(root)) / size
    if not (k < x1 and x0 < m):
        raise scope_error(calc_id, "the operating line meets the equilibrium curve first.", "Raise the vapour flow.")
    factor = (p - r * k) / (p - r * m)
    ratio = (x0 - k) / (m - x0) * (m - x1) / (x1 - k)
    return math.log(ratio) / abs(math.log(factor))
