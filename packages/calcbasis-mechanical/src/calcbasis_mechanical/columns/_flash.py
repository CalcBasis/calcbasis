"""Equilibrium flash of a mixture whose vapour is an ideal gas."""

from __future__ import annotations

from ._antoine import antoine
from ._common import bisect, value_error


def components(calc_id: str, v):
    """Rows as (mole fraction, activity coefficient, Antoine curve), with fractions that add up to 1."""
    rows = v["components"]
    whole = sum(row["fraction"] for row in rows)
    if abs(whole - 1.0) > 0.005:
        raise value_error(calc_id, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    return [(row["fraction"] / whole, row["activity_coefficient"], antoine(calc_id, v, row)) for row in rows]


def bubble_pressure(parts, t: float) -> float:
    return sum(z * g * fluid.pressure(t) for z, g, fluid in parts if z > 0.0)


def dew_pressure(parts, t: float) -> float:
    return 1.0 / sum(z / (g * fluid.pressure(t)) for z, g, fluid in parts if z > 0.0)


def boiling_range(parts, pressure: float) -> tuple[float, float]:
    """Bubble and dew temperature at a pressure."""
    ends = [fluid.temperature(pressure / g) for z, g, fluid in parts if z > 0.0]
    low, high = min(ends), max(ends)
    return (
        bisect(lambda t: bubble_pressure(parts, t) - pressure, low, high, 100),
        bisect(lambda t: dew_pressure(parts, t) - pressure, low, high, 100),
    )


def split(parts, t: float, pressure: float) -> tuple[float, list[float], list[float]]:
    """Vapour share with the liquid and vapour composition; 0 or 1 outside the two-phase range."""
    if bubble_pressure(parts, t) <= pressure:
        share = 0.0
    elif dew_pressure(parts, t) >= pressure:
        share = 1.0
    else:
        ratio = [(z, g * fluid.pressure(t) / pressure - 1.0) for z, g, fluid in parts if z > 0.0]
        share = bisect(lambda s: -sum(z * k / (1.0 + s * k) for z, k in ratio), 0.0, 1.0, 100)
    if share in (0.0, 1.0):
        same = [z for z, _, _ in parts]
        return share, same, same
    liquid, vapor = [], []
    for z, g, fluid in parts:
        k = g * fluid.pressure(t) / pressure if z > 0.0 else 1.0
        liquid.append(z / (1.0 + share * (k - 1.0)))
        vapor.append(k * liquid[-1])
    return share, liquid, vapor
