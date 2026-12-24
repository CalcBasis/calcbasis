"""Factors for the limits of the mean and of the 5 % value of a batch, from a sample with unknown scatter."""

from __future__ import annotations

import math
from functools import cache
from statistics import NormalDist

from ._column import solve

QUANTILE = NormalDist().inv_cdf(0.95)


@cache
def tolerance_factor(count: int, level: float, quantile: float = QUANTILE) -> float:
    """k for which mean − k·s lies below the 5 % value of a normal batch with the probability level.

    With quantile 0 it is the same for the mean of the batch. k·√n follows the noncentral t distribution.
    Its probability is an integral over the scatter of the sample.
    """
    freedom = count - 1
    shift = quantile * math.sqrt(count)
    spread = 9.0 / math.sqrt(2.0 * freedom)
    low, high = max(1.0 - spread, 1e-9), 1.0 + spread
    steps = 400
    size = (high - low) / steps
    base = math.log(2.0) + freedom / 2.0 * math.log(freedom / 2.0) - math.lgamma(freedom / 2.0)
    points = []
    for i in range(steps + 1):
        u = low + i * size
        weight = (1.0 if i in (0, steps) else 4.0 if i % 2 else 2.0) * size / 3.0
        points.append((u, weight * math.exp(base + (freedom - 1.0) * math.log(u) - freedom * u**2 / 2.0)))
    root_n = math.sqrt(count)

    def probability(k):
        return sum(w * 0.5 * math.erfc((shift - k * root_n * u) / math.sqrt(2.0)) for u, w in points)

    return solve(lambda k: probability(k) - level, 0.0, 10.0)
