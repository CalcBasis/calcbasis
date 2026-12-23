"""Stress in elastic ground below loaded areas (Boussinesq), its mean over depth, and settlement by layers."""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence

from calcbasis import CalcError, Param

_NODES = (
    (0.0, 128.0 / 225.0),
    (math.sqrt(5.0 - 2.0 * math.sqrt(10.0 / 7.0)) / 3.0, (322.0 + 13.0 * math.sqrt(70.0)) / 900.0),
    (math.sqrt(5.0 + 2.0 * math.sqrt(10.0 / 7.0)) / 3.0, (322.0 - 13.0 * math.sqrt(70.0)) / 900.0),
)

Rectangle = tuple[float, float, float, float]  # x and y of the centre from the point, side along x, side along y


def corner(b: float, length: float, z: float) -> float:
    """Stress below a corner of an evenly loaded rectangle, over the load (GB 50007, Table K.0.1-1)."""
    if z <= 0.0:
        return 0.25
    root = math.sqrt(b * b + length * length + z * z)
    part = b * length * z * (b * b + length * length + 2.0 * z * z)
    part /= (length * length + z * z) * (b * b + z * z) * root
    return (part + math.atan2(b * length, z * root)) / (2.0 * math.pi)


def triangle_low_corner(b: float, length: float, z: float) -> float:
    """Stress below the unloaded corner of a load that grows along b from 0 to 1 (GB 50007, Table K.0.2)."""
    if z <= 0.0:
        return 0.0
    m, n = length / b, z / b
    first = 1.0 / math.sqrt(m * m + n * n)
    second = n * n / ((1.0 + n * n) * math.sqrt(1.0 + m * m + n * n))
    return m * n / (2.0 * math.pi) * (first - second)


def circle_centre(radius: float, z: float) -> float:
    """Stress below the centre of an evenly loaded circle, over the load (GB 50007, Table K.0.3)."""
    return 1.0 if z <= 0.0 else 1.0 - (1.0 + (radius / z) ** 2) ** -1.5


def below_point(rectangle: Rectangle, z: float) -> float:
    """Stress below the point (0, 0) from an evenly loaded rectangle anywhere, by adding corner values."""
    x, y, b, length = rectangle
    total = 0.0
    for sx, side_x in ((1.0, x + b / 2.0), (-1.0, x - b / 2.0)):
        for sy, side_y in ((1.0, y + length / 2.0), (-1.0, y - length / 2.0)):
            if side_x and side_y:
                sign = sx * sy * math.copysign(1.0, side_x) * math.copysign(1.0, side_y)
                total += sign * corner(abs(side_x), abs(side_y), z)
    return max(total, 0.0)


def smallest_distance(rectangle: Rectangle) -> float:
    """Smallest distance from the point to a side line of the rectangle; it sets the steps of the integration."""
    x, y, b, length = rectangle
    sides = (abs(x + b / 2.0), abs(x - b / 2.0), abs(y + length / 2.0), abs(y - length / 2.0))
    return min(s for s in sides if s > 1e-6 * max(b, length))


def integral(stress: Callable[[float], float], top: float, bottom: float, scale: float) -> float:
    """Integral of a stress over the depth. The steps grow with the depth, because the curve gets flatter."""
    total, z = 0.0, top
    while z < bottom:
        end = min(z + 0.25 * max(scale, z), bottom)
        half, mid = (end - z) / 2.0, (end + z) / 2.0
        for x, weight in _NODES:
            pair = stress(mid + half * x) + (stress(mid - half * x) if x else 0.0)
            total += half * weight * pair
        z = end
    return total


LAYERS = Param(
    "layers",
    "Soil layers below the base, from the top down to the depth of the calculation.",
    kind="table",
    fields=(
        Param("thickness", "Thickness of the layer.", unit="m", symbol="h_i", hard_min=0.0, hard_min_exclusive=True),
        Param(
            "modulus",
            "Compression modulus of the layer for the pressure range from its own weight to the full stress.",
            unit="MPa",
            symbol="E_si",
            hard_min=0.0,
            hard_min_exclusive=True,
        ),
    ),
    max_rows=50,
)


def step(width: float) -> float:
    """Δz of GB 50007, Table 5.3.7: thickness of the lowest slice that is tested, for a base width in m."""
    return 0.3 if width <= 2.0 else 0.6 if width <= 4.0 else 0.8 if width <= 8.0 else 1.0


def by_layers(
    stress: Callable[[float], float], layers: Sequence[dict[str, float]], scale: float, slice_height: float
) -> dict[str, float]:
    """Settlement in mm from a stress in kPa, with the share of the lowest slice (GB 50007, 5.3.5 to 5.3.7)."""
    depth = sum(row["thickness"] for row in layers)
    cut = max(depth - slice_height, 0.0)
    settlement = area = lowest = z = 0.0
    for row in layers:
        end = z + row["thickness"]
        middle = min(max(cut, z), end)
        upper = integral(stress, z, middle, scale)
        lower = integral(stress, middle, end, scale)
        area += upper + lower
        settlement += (upper + lower) / row["modulus"]
        lowest += lower / row["modulus"]
        z = end
    return {
        "depth": depth,
        "settlement": settlement,
        "area": area,
        "modulus": area / settlement if settlement > 0.0 else 0.0,
        "share": 100.0 * lowest / settlement if settlement > 0.0 else 0.0,
    }


_MODULI = (2.5, 4.0, 7.0, 15.0, 20.0)
_FULL = (1.4, 1.3, 1.0, 0.4, 0.2)
_LIGHT = (1.1, 1.0, 0.7, 0.4, 0.2)


def _between(x: float, xs: Sequence[float], ys: Sequence[float]) -> float:
    if x <= xs[0]:
        return ys[0]
    for x0, x1, y0, y1 in zip(xs, xs[1:], ys, ys[1:], strict=False):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return ys[-1]


def experience_factor(modulus: float, load_ratio: float) -> float:
    """ψ_s of GB 50007, Table 5.3.5, from the mean modulus in MPa and p_0/f_ak, linear between the entries."""
    full, light = _between(modulus, _MODULI, _FULL), _between(modulus, _MODULI, _LIGHT)
    return light + (full - light) * (min(max(load_ratio, 0.75), 1.0) - 0.75) / 0.25


def need(value: float | None, name: str, calc_id: str, why: str) -> float:
    if value is None:
        raise CalcError("missing_input", f"{calc_id}: {name} is missing.", hint=why)
    return value
