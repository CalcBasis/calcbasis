"""Walls of liquid tanks by elastic theory: round walls (closed solution) and flat walls fixed on three sides (Ritz)."""

from __future__ import annotations

import cmath
import math
from collections.abc import Callable
from functools import cache

from ._plate import _solve


class RoundWall:
    """Round wall with a free top under liquid pressure up to its top. Lengths in m, load in kN/m2.

    extra: even pressure over the whole height on top of the liquid.

    The hoop pull N follows N'''' + 4·λ⁴·N = 4·λ⁴·γ·(H − x)·r, with x from the base. Outward deflection gives N, and
    M = −N''/(4·λ⁴·r) bends the wall in the vertical direction, positive with tension on the outer face.
    """

    def __init__(
        self,
        height: float,
        radius: float,
        thickness: float,
        weight: float,
        poisson: float,
        base: str,
        extra: float = 0.0,
    ):
        self.h, self.r, self.weight, self.extra = height, radius, weight, extra
        self.rate = (3.0 * (1.0 - poisson**2)) ** 0.25 / math.sqrt(radius * thickness)
        self.parts = [0.0] * 4
        if base == "sliding":
            return
        load = (weight * height + extra) * radius
        rows = [self._row(0.0, 0), self._row(0.0, 1 if base == "fixed" else 2)]
        rows += [self._row(height, 2), self._row(height, 3)]
        self.parts = _solve(rows, [-load, weight * radius / self.rate if base == "fixed" else 0.0, 0.0, 0.0])

    def _row(self, x: float, order: int) -> list[float]:
        """The four shapes at x, derived order times, over λ to that power."""
        up = complex(-1.0, 1.0)
        down = complex(1.0, -1.0)
        low = up**order * cmath.exp(up * self.rate * x)
        high = down**order * cmath.exp(down * self.rate * (x - self.h))
        return [low.real, low.imag, high.real, high.imag]

    def _shape(self, x: float, order: int) -> float:
        return sum(p * s for p, s in zip(self.parts, self._row(x, order), strict=True))

    def hoop(self, x: float) -> float:
        """Hoop pull in kN/m."""
        return (self.weight * (self.h - x) + self.extra) * self.r + self._shape(x, 0)

    def moment(self, x: float) -> float:
        """Vertical moment in kN·m/m."""
        return -self._shape(x, 2) / (4.0 * self.rate**2 * self.r)

    def shear(self, x: float) -> float:
        """Shear force in kN/m."""
        return -self._shape(x, 3) / (4.0 * self.rate * self.r)


def highest(value: Callable[[float], float], low: float, high: float, steps: int = 200) -> tuple[float, float]:
    """Place and size of the largest value between low and high."""
    size = (high - low) / steps
    best = max(range(steps + 1), key=lambda i: value(low + i * size))
    a, b = max(low + (best - 1) * size, low), min(low + (best + 1) * size, high)
    golden = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(40):
        c, d = b - golden * (b - a), a + golden * (b - a)
        if value(c) > value(d):
            b = d
        else:
            a = c
    return max(((x, value(x)) for x in (0.5 * (a + b), low, high)), key=lambda pair: pair[1])


ACROSS, UPWARD, NODES = 11, 15, 28


def _legendre(count: int, t: float) -> list[tuple[float, float, float]]:
    """Legendre polynomials at t with their first two derivatives."""
    out = [(1.0, 0.0, 0.0), (t, 1.0, 0.0)]
    for n in range(1, count - 1):
        (p0, d0, s0), (p1, d1, s1) = out[-2], out[-1]
        a, b = (2 * n + 1) / (n + 1), n / (n + 1)
        out.append((a * t * p1 - b * p0, a * (p1 + t * d1) - b * d0, a * (2.0 * d1 + t * s1) - b * s0))
    return out[:count]


@cache
def _nodes() -> tuple[tuple[float, float], ...]:
    """Places and weights of Gauss for −1 to 1."""
    out = []
    for i in range(NODES):
        t = math.cos(math.pi * (i + 0.75) / (NODES + 0.5))
        for _ in range(50):
            p, d, _s = _legendre(NODES + 1, t)[NODES]
            t -= p / d
        out.append((t, 2.0 / ((1.0 - t * t) * _legendre(NODES + 1, t)[NODES][1] ** 2)))
    return tuple(out)


def _across(s: float) -> list[tuple[float, float, float]]:
    """Even shapes over s from −1 to 1, flat and zero at both ends."""
    g, g1, g2 = (1.0 - s * s) ** 2, -4.0 * s * (1.0 - s * s), 12.0 * s * s - 4.0
    return [(g * p, g1 * p + g * d, g2 * p + 2.0 * g1 * d + g * q) for p, d, q in _legendre(2 * ACROSS, s)[::2]]


def _upward(z: float) -> list[tuple[float, float, float]]:
    """Shapes over z from 0 to 1, flat and zero at the base, free at the top."""
    return [
        (z * z * p, 2.0 * z * p + z * z * 2.0 * d, 2.0 * p + 8.0 * z * d + z * z * 4.0 * q)
        for p, d, q in _legendre(UPWARD, 2.0 * z - 1.0)
    ]


@cache
def _products():
    """Integrals of products of the shapes, by order of the derivatives."""
    sides = [(w, _across(t)) for t, w in _nodes()]
    ups = [(w / 2.0, _upward((t + 1.0) / 2.0)) for t, w in _nodes()]

    def table(points, count, m, n):
        return [[sum(w * f[i][m] * f[j][n] for w, f in points) for j in range(count)] for i in range(count)]

    orders = ((0, 0), (1, 1), (2, 2), (2, 0))
    even = [sum(w * f[i][0] for w, f in sides) for i in range(ACROSS)]
    level = [sum(w * f[j][0] for w, f in ups) for j in range(UPWARD)]
    slope = [
        sum(w * f[j][0] * (1.0 - (t + 1.0) / 2.0) for (w, f), (t, _w) in zip(ups, _nodes(), strict=True))
        for j in range(UPWARD)
    ]
    return (
        {o: table(sides, ACROSS, *o) for o in orders},
        {o: table(ups, UPWARD, *o) for o in orders},
        even,
        level,
        slope,
    )


class FlatWall:
    """Flat wall, fixed at both sides and at the base, free at the top. The load falls evenly from base to top.

    Lengths in m, load in kN/m2, moments in kN·m/m, positive with tension on the face away from the load.
    """

    def __init__(self, length: float, height: float, top: float, base: float, poisson: float):
        self.half, self.h, self.nu = length / 2.0, height, poisson
        a, h = self.half, height
        side, up, even, level, slope = _products()
        spots = [(i, j) for i in range(ACROSS) for j in range(UPWARD)]
        rows = []
        for i, j in spots:
            row = []
            for m, n in spots:
                row.append(
                    side[2, 2][i][m] * up[0, 0][j][n] / a**4
                    + side[0, 0][i][m] * up[2, 2][j][n] / h**4
                    + poisson * (side[2, 0][i][m] * up[2, 0][n][j] + side[2, 0][m][i] * up[2, 0][j][n]) / (a * h) ** 2
                    + 2.0 * (1.0 - poisson) * side[1, 1][i][m] * up[1, 1][j][n] / (a * h) ** 2
                )
            rows.append(row)
        right = [even[i] * (top * level[j] + (base - top) * slope[j]) for i, j in spots]
        self.parts = _solve(rows, right)

    def at(self, s: float, z: float) -> tuple[float, float, float]:
        """Deflection times the stiffness, moment along the wall, moment up the wall. s from −1 to 1, z from 0 to 1."""
        fs, fz = _across(s), _upward(z)
        w = wxx = wzz = 0.0
        for i, (f, _d, f2) in enumerate(fs):
            line = self.parts[i * UPWARD : (i + 1) * UPWARD]
            w0 = sum(p * g[0] for p, g in zip(line, fz, strict=True))
            w2 = sum(p * g[2] for p, g in zip(line, fz, strict=True))
            w += f * w0
            wxx += f2 * w0
            wzz += f * w2
        wxx /= self.half**2
        wzz /= self.h**2
        return w, -(wxx + self.nu * wzz), -(wzz + self.nu * wxx)
