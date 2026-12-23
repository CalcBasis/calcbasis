"""Geometry and soil reaction of a rectangular pad footing below one column, shared by the codes."""

from __future__ import annotations

import math
from dataclasses import dataclass

from calcbasis import CalcError, Param

from ._gb import positive, zero

LOADS = "Design load of the column, with load factors, without the weight of the footing and of the soil on it."
CENTRED = "The column stands in the middle of the footing."
WEIGHT = "The weight of the footing and of the soil on it presses straight down and causes no bending and no shear."
FULL_MOMENT = "The whole column moment is taken in the punching check. The soil inside the perimeter would take a small part of it."


def pad_inputs(moment: bool = True) -> tuple[Param, ...]:
    first = (positive("load", LOADS, "kN", "N"),)
    if moment:
        first += (zero("moment", "Design moment at the base, acting along the length.", "kN*m", "M", "a centred load"),)
    return (
        *first,
        positive("width", "Width of the footing.", "m", "B"),
        positive("length", "Length of the footing, in the direction of the moment.", "m", "L"),
        positive("column_length", "Side of the column along the length of the footing.", "mm", "c_1"),
        positive("column_width", "Side of the column along the width of the footing.", "mm", "c_2"),
        positive("height", "Height of the footing.", "mm", "h"),
        positive(
            "steel_cover",
            "Distance from the bottom to the middle between the two layers of bars.",
            "mm",
            "a_s",
        ),
    )


@dataclass(frozen=True)
class Pad:
    """Lengths in mm, forces in N, pressures in MPa."""

    load: float
    moment: float
    width: float
    length: float
    c1: float
    c2: float
    d: float

    @property
    def mean(self) -> float:
        return self.load / (self.width * self.length)

    @property
    def edge(self) -> float:
        """Extra pressure at the edge from the moment."""
        return 6.0 * self.moment / (self.width * self.length**2)

    @property
    def out_l(self) -> float:
        return (self.length - self.c1) / 2.0

    @property
    def out_b(self) -> float:
        return (self.width - self.c2) / 2.0

    def shear_l(self, a: float) -> float:
        """Soil force beyond a section at the distance a from the column, along the length."""
        out = max(self.out_l - a, 0.0)
        return self.width * out * (self.mean + self.edge * (1.0 - out / self.length))

    def shear_b(self, a: float) -> float:
        return self.length * max(self.out_b - a, 0.0) * self.mean

    def moment_l(self) -> float:
        out = self.out_l
        extra = 2.0 * self.edge / self.length * (self.c1 / 4.0 + out / 3.0) * out**2
        return self.width * (self.mean * out**2 / 2.0 + extra)

    def moment_b(self) -> float:
        return self.length * self.mean * self.out_b**2 / 2.0

    def inside(self, a: float) -> float:
        """Load that a square-cornered perimeter at the distance a from the column has to carry."""
        area = min(self.c1 + 2.0 * a, self.length) * min(self.c2 + 2.0 * a, self.width)
        return max(self.load - self.mean * area, 0.0)

    def eccentric_shear(self) -> tuple[float, float, float, float, float]:
        """Largest stress on the perimeter at d/2 (ACI 318-95, 11.12.6, and IS 456, 31.6.2), with b_0, V, gamma_v, J."""
        a, b, d = self.c1 + self.d, self.c2 + self.d, self.d
        around = 2.0 * (a + b)
        force = self.inside(d / 2.0)
        by_shear = 1.0 - 1.0 / (1.0 + 2.0 / 3.0 * math.sqrt(a / b))
        polar = d * a**3 / 6.0 + a * d**3 / 6.0 + d * b * a**2 / 2.0
        stress = force / (around * d)
        if a < self.length and b < self.width:
            stress += by_shear * self.moment * a / 2.0 / polar
        return stress, around, force, by_shear, polar


def read_pad(v: dict, calc_id: str) -> Pad:
    pad = Pad(
        v["load"] * 1e3,
        (v.get("moment") or 0.0) * 1e6,
        v["width"] * 1e3,
        v["length"] * 1e3,
        v["column_length"],
        v["column_width"],
        v["height"] - v["steel_cover"],
    )
    if pad.out_l <= 0.0 or pad.out_b <= 0.0 or pad.d <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the column must be smaller than the footing, and steel_cover below height.",
            hint="width and length are in m, the other sizes in mm unless you give other units.",
        )
    if pad.edge > pad.mean * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: one edge of the footing lifts off (M/N = {pad.moment / pad.load:.4g} mm, above L/6).",
            hint="Make the footing longer or reduce the moment.",
        )
    return pad


def worst(use, top: float) -> tuple[float, float]:
    """Largest value of use(a) for 0 < a <= top, and its place."""
    steps = 400
    spots = [top * (i + 1) / steps for i in range(steps)]
    best = max(range(steps), key=lambda i: use(spots[i]))
    low, high = spots[max(best - 1, 0)], spots[min(best + 1, steps - 1)]
    for _ in range(60):
        one, two = low + (high - low) / 3.0, high - (high - low) / 3.0
        low, high = (one, high) if use(one) < use(two) else (low, two)
    return max((use(a), a) for a in (spots[best], (low + high) / 2.0, top))


def central_band(length: float, width: float) -> float:
    """Share of the short bars in the band as wide as the short side (ACI 318-95, 15.4.4, and IS 456, 34.3.1)."""
    return 2.0 / (max(length, width) / min(length, width) + 1.0)


def en_moment_factor(ratio: float) -> float:
    """k of EN 1992-1-1, Table 6.1, for the ratio c1/c2."""
    points = ((0.5, 0.45), (1.0, 0.60), (2.0, 0.70), (3.0, 0.80))
    if ratio <= 0.5:
        return 0.45
    for (x1, k1), (x2, k2) in zip(points, points[1:], strict=False):
        if ratio <= x2:
            return k1 + (k2 - k1) * (ratio - x1) / (x2 - x1)
    return 0.80
