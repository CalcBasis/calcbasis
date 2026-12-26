"""Equilibrium and pinch of two components with a constant relative volatility."""

from __future__ import annotations

from ._common import bisect, scope_error


def vapor(a: float, x: float) -> float:
    return a * x / (1.0 + (a - 1.0) * x)


def liquid(a: float, y: float) -> float:
    return y / (a - (a - 1.0) * y)


def minimum_reflux(calc_id: str, a: float, feed: float, top: float, q: float) -> float:
    """Reflux ratio at which the operating lines meet on the equilibrium curve."""
    x = bisect(lambda x: q * x + (1.0 - q) * vapor(a, x) - feed, 0.0, 1.0)
    y = vapor(a, x)
    if top <= y:
        raise scope_error(
            calc_id, "a single flash reaches this distillate; no column is needed.", "Check the purities."
        )
    return (top - y) / (y - x)
