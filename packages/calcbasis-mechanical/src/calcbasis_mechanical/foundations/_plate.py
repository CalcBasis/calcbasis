"""Elastic rectangular plate with a pressure that changes along its height, by the Ritz method."""

from __future__ import annotations

import math
from functools import lru_cache

from ._raft import _solve

ACROSS, UP = 8, 13  # terms along the length (symmetrical ones only) and along the height
HOLD = {"free": 0, "pinned": 1, "fixed": 2}
Poly = tuple[float, ...]


@lru_cache(maxsize=4)
def _nodes(n: int) -> tuple[tuple[float, float], ...]:
    """Points and weights of Gauss and Legendre."""
    found = []
    for i in range(n):
        x = math.cos(math.pi * (i + 0.75) / (n + 0.5))
        for _ in range(100):
            p, before = 1.0, 0.0
            for k in range(n):
                p, before = ((2 * k + 1) * x * p - k * before) / (k + 1), p
            slope = n * (x * p - before) / (x * x - 1.0)
            step = p / slope
            x -= step
            if abs(step) < 1e-15:
                break
        found.append((x, 2.0 / ((1.0 - x * x) * slope**2)))
    return tuple(found)


def _values(x: float, count: int, low: int, high: int, even: bool) -> list[tuple[float, float, float]]:
    """Shape functions (1+x)^low (1-x)^high P_n(x) at x with their first and second derivatives."""
    f = (1.0 + x) ** low * (1.0 - x) ** high
    f1 = low * (1.0 + x) ** max(low - 1, 0) * (1.0 - x) ** high - high * (1.0 + x) ** low * (1.0 - x) ** max(
        high - 1, 0
    )
    f2 = (
        (low * (low - 1) * (1.0 - x) ** high if low == 2 else 0.0)
        + (high * (high - 1) * (1.0 + x) ** low if high == 2 else 0.0)
        - 2.0 * low * high * (1.0 + x) ** max(low - 1, 0) * (1.0 - x) ** max(high - 1, 0)
    )
    p, p1, p2 = [1.0, x], [0.0, 1.0], [0.0, 0.0]
    top = 2 * count if even else count
    for n in range(1, top):
        p.append(((2 * n + 1) * x * p[n] - n * p[n - 1]) / (n + 1))
        p1.append(p1[n - 1] + (2 * n + 1) * p[n])
        p2.append(p2[n - 1] + (2 * n + 1) * p1[n])
    pick = range(0, 2 * count, 2) if even else range(count)
    return [(f * p[n], f1 * p[n] + f * p1[n], f2 * p[n] + 2.0 * f1 * p1[n] + f * p2[n]) for n in pick]


class Plate:
    """Plate of length by height. The height runs from the top edge (0) to the base. Sides are held alike."""

    def __init__(self, length: float, height: float, edges: tuple[str, str, str], top: float, base: float, nu: float):
        self.length, self.height, self.nu = length, height, nu
        self.side, self.up = (HOLD[edges[1]],) * 2, (HOLD[edges[0]], HOLD[edges[2]])
        x_table = [(w, _values(x, ACROSS, *self.side, True)) for x, w in _nodes(24)]
        y_table = [(w, x, _values(x, UP, *self.up, False)) for x, w in _nodes(24)]

        def table(points, a, b, count):
            return [[sum(w * f[i][a] * f[j][b] for w, *_, f in points) for j in range(count)] for i in range(count)]

        gx, gy = 2.0 / length, 2.0 / height
        x00, x11, x22, x02 = (table(x_table, a, b, ACROSS) for a, b in ((0, 0), (1, 1), (2, 2), (0, 2)))
        y00, y11, y22, y02 = (table(y_table, a, b, UP) for a, b in ((0, 0), (1, 1), (2, 2), (0, 2)))
        push_x = [sum(w * f[i][0] for w, f in x_table) for i in range(ACROSS)]
        push_y = [sum(w * f[j][0] * (top + (base - top) * (y + 1.0) / 2.0) for w, y, f in y_table) for j in range(UP)]
        pairs = [(i, j) for i in range(ACROSS) for j in range(UP)]
        a = [
            [
                gx**4 * x22[i][k] * y00[j][n]
                + gy**4 * x00[i][k] * y22[j][n]
                + (gx * gy) ** 2
                * (nu * (x02[i][k] * y02[n][j] + x02[k][i] * y02[j][n]) + 2.0 * (1.0 - nu) * x11[i][k] * y11[j][n])
                for k, n in pairs
            ]
            for i, j in pairs
        ]
        size = [1.0 / math.sqrt(a[i][i]) for i in range(len(pairs))]
        a = [[a[i][j] * size[i] * size[j] for j in range(len(pairs))] for i in range(len(pairs))]
        b = [push_x[i] * push_y[j] * size[n] for n, (i, j) in enumerate(pairs)]
        self.terms = [(i, j, c * s) for (i, j), c, s in zip(pairs, _solve(a, b), size, strict=True)]

    def moments(self, x: float, y: float) -> tuple[float, float]:
        """Moments along the length and along the height, x from the middle of the plate, y from the top.
        Positive ones stretch the face away from the pressure."""
        fx = _values(2.0 * x / self.length, ACROSS, *self.side, True)
        fy = _values(2.0 * y / self.height - 1.0, UP, *self.up, False)
        gx, gy = (2.0 / self.length) ** 2, (2.0 / self.height) ** 2
        wx = -gx * sum(c * fx[i][2] * fy[j][0] for i, j, c in self.terms)
        wy = -gy * sum(c * fx[i][0] * fy[j][2] for i, j, c in self.terms)
        return wx + self.nu * wy, wy + self.nu * wx

    def largest(self, which: int, xs: tuple[float, float], ys: tuple[float, float], sign: float) -> float:
        """Largest moment of one direction and sign in a part of the plate, at least 0."""

        def value(px: float, py: float) -> float:
            return sign * self.moments(px, py)[which]

        nx, ny = 12 if xs[1] > xs[0] else 0, 24 if ys[1] > ys[0] else 0
        dx, dy = (xs[1] - xs[0]) / max(nx, 1), (ys[1] - ys[0]) / max(ny, 1)
        best, px, py = max(
            (value(xs[0] + i * dx, ys[0] + j * dy), xs[0] + i * dx, ys[0] + j * dy)
            for i in range(nx + 1)
            for j in range(ny + 1)
        )
        while max(dx / self.length, dy / self.height) > 1e-4:
            dx, dy = dx / 2.0, dy / 2.0
            for tx, ty in ((px - dx, py), (px + dx, py), (px, py - dy), (px, py + dy)):
                if xs[0] <= tx <= xs[1] and ys[0] <= ty <= ys[1]:
                    now = value(tx, ty)
                    if now > best:
                        best, px, py = now, tx, ty
        return max(best, 0.0)
