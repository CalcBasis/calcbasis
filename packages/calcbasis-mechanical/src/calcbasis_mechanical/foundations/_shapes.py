"""Linear soil pressure without tension under round, ring-shaped and eight-sided bases.

All functions take the contact edge x0 (the line of zero pressure) and return the integrals over the part
of the base with x > x0: its area, the volume of the pressure (x - x0) and its moment about the centre.
"""

from __future__ import annotations

import math
from collections.abc import Callable

from calcbasis import CalcError

Integrals = tuple[float, float, float]
OCTAGON_SIDE = math.sqrt(2.0) - 1.0  # side over the distance across the flats
INERTIA = (4.0 * math.sqrt(2.0) - 5.0) / 12.0  # second moment of area over the fourth power of the same distance


def disc(radius: float, x0: float) -> Integrals:
    c = min(max(x0 / radius, -1.0), 1.0)
    root = math.sqrt(max(1.0 - c * c, 0.0))
    area = radius**2 * (math.acos(c) - c * root)
    first = 2.0 / 3.0 * radius**3 * root**3
    second = radius**4 / 4.0 * (math.acos(c) + c * root * (1.0 - 2.0 * c * c))
    return area, first - x0 * area, second - x0 * first


def ring(outer: float, inner: float, x0: float) -> Integrals:
    full = disc(outer, x0)
    if inner <= 0.0:
        return full
    hole = disc(inner, x0)
    return full[0] - hole[0], full[1] - hole[1], full[2] - hole[2]


def octagon(across_flats: float, corner: bool, x0: float) -> Integrals:
    """Regular octagon; corner tells whether the pressed edge is a corner or a flat side."""
    half = across_flats / 2.0
    side = across_flats * OCTAGON_SIDE
    if corner:
        far = half / math.cos(math.pi / 8.0)
        near = far * math.sqrt(0.5)
        points = ((-far, 0.0), (-near, 2.0 * near), (0.0, 2.0 * far), (near, 2.0 * near), (far, 0.0))
    else:
        points = ((-half, side), (-side / 2.0, across_flats), (side / 2.0, across_flats), (half, side))
    area = volume = moment = 0.0
    for (xa, wa), (xb, wb) in zip(points, points[1:], strict=False):
        if xb <= x0:
            continue
        start = max(xa, x0)
        w0 = wa + (wb - wa) * (start - xa) / (xb - xa)
        step, mid, w1 = xb - start, (start + xb) / 2.0, (w0 + wb) / 2.0
        # Simpson's rule is exact here: the integrands are at most cubic.
        area += step * w1
        volume += step / 6.0 * (w0 * (start - x0) + 4.0 * w1 * (mid - x0) + wb * (xb - x0))
        moment += step / 6.0 * (w0 * start * (start - x0) + 4.0 * w1 * mid * (mid - x0) + wb * xb * (xb - x0))
    return area, volume, moment


def pressure(
    load: float, moment: float, edge: float, modulus: float, shape: Callable[[float], Integrals], calc_id: str
) -> dict[str, float]:
    """Soil pressure for a load and a moment. edge is the distance from the centre to the pressed edge."""
    area = shape(-edge)[0]
    e = abs(moment) / load
    mean = load / area
    kern = modulus / area
    result = {"area": area, "mean": mean, "e": e, "kern": kern}
    if e <= kern:
        change = abs(moment) / modulus
        return {**result, "max": mean + change, "min": max(mean - change, 0.0), "contact": 2.0 * edge, "share": 100.0}
    limit = edge * (1.0 - 1e-6)
    if e >= edge * 0.95:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the resultant is {e:.4g} m from the centre, at or beyond the edge at {edge:.4g} m. The base tips over.",
            hint="Make the base larger, add weight, or reduce the moment.",
        )
    low, high = -edge, limit
    for _ in range(200):
        x0 = (low + high) / 2.0
        _, volume, turning = shape(x0)
        if turning < e * volume:
            low = x0
        else:
            high = x0
        if high - low < 1e-13 * edge:
            break
    x0 = (low + high) / 2.0
    pressed, volume, _ = shape(x0)
    return {
        **result,
        "max": load * (edge - x0) / volume,
        "min": 0.0,
        "contact": edge - x0,
        "share": 100.0 * pressed / area,
    }
