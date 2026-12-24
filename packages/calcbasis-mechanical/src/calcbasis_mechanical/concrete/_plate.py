"""Thin rectangular plate under an even load, each edge simply supported or fixed.

The plate on four simple supports has a closed series. A moment along each fixed edge, as a sine series, turns the edge
back to zero slope. Lengths in m, load in kN/m2, stiffness in kN.m, so moments are in kN.m/m.
"""

from __future__ import annotations

import math

TERMS = 21  # sine terms on a short edge; a longer edge gets more in proportion


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Gauss elimination with a pivot search that skips empty places. Changes a and b."""
    n = len(b)
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[p], b[i], b[p] = a[p], a[i], b[p], b[i]
        row, pivot = a[i], a[i][i]
        filled = [c for c in range(i, n) if row[c]]
        for r in range(i + 1, n):
            factor = a[r][i] / pivot
            if factor:
                line = a[r]
                for c in filled:
                    line[c] -= factor * row[c]
                b[r] -= factor * b[i]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (b[i] - sum(a[i][c] * x[c] for c in range(i + 1, n))) / a[i][i]
    return x


def _edge(beta: float, length: float, far: float) -> tuple[float, float]:
    """Shape and second derivative at the distance far from the opposite edge, for a unit moment on the edge, times D."""
    g = beta * length
    ratio = math.exp(beta * far - g) * (1.0 - math.exp(-2.0 * beta * far)) / (1.0 - math.exp(-2.0 * g))
    even = math.exp(beta * far - g) * (1.0 + math.exp(-2.0 * beta * far)) / (1.0 - math.exp(-2.0 * g))
    lift = length / math.tanh(g)
    return (lift * ratio - far * even) / (2.0 * beta), (beta * lift * ratio - 2.0 * ratio - beta * far * even) / 2.0


def _edge_slopes(beta: float, length: float) -> tuple[float, float]:
    """Slope into the plate at the loaded edge and at the opposite one, for a unit moment, times D."""
    g = beta * length
    tanh, tail = math.tanh(g), 2.0 * math.exp(-g) / (1.0 - math.exp(-2.0 * g))  # tail = 1/sinh(g)
    return (1.0 / tanh - g * tail**2) / (2.0 * beta), (g / tanh - 1.0) * tail / (2.0 * beta)


class Plate:
    """fixed tells for x = 0, x = a, y = 0, y = b whether the edge is fixed."""

    def __init__(self, a: float, b: float, fixed: tuple[bool, bool, bool, bool], load: float, poisson: float):
        self.a, self.b, self.nu, self.load = a, b, poisson, load
        short = min(a, b)
        counts = [math.ceil(TERMS * side / short) for side in (b, b, a, a)]
        self.terms = counts[0], counts[2]
        self.edge = [[0.0] * count for count in counts]
        sides = (0, 1, 2, 3) if b >= a else (2, 3, 0, 1)  # long edges first keeps the elimination short
        spots = [(s, n) for s in sides if fixed[s] for n in range(counts[s])]
        if not spots:
            return
        rows, right = [], []
        for s, n in spots:
            along, across = (b, a) if s < 2 else (a, b)
            beta = (n + 1) * math.pi / along
            near, far = _edge_slopes(beta, across)
            row = []
            for t, m in spots:
                if t // 2 == s // 2:
                    row.append((near if t == s else far) if m == n else 0.0)
                    continue
                alpha = (m + 1) * math.pi / across
                value = 2.0 / along * beta * alpha / (alpha**2 + beta**2) ** 2
                if s % 2:  # slope at the far edge, measured into the plate
                    value *= -math.cos((m + 1) * math.pi)
                if t % 2:  # the moment stands on the far edge
                    value *= -math.cos((n + 1) * math.pi)
                row.append(value)
            rows.append(row)
            right.append(-self._load_slope(beta, across, n + 1))
        for (s, n), value in zip(spots, _solve(rows, right), strict=True):
            self.edge[s][n] = value

    def _load_slope(self, beta: float, across: float, n: int) -> float:
        """Slope into the plate at a simply supported edge from the load, times D."""
        if n % 2 == 0:
            return 0.0
        g = beta * across / 2.0
        tanh = math.tanh(g)
        return 4.0 * self.load / (n * math.pi) / (2.0 * beta**3) * (tanh - g * (1.0 - tanh**2))

    def edge_moment(self, side: int, place: float) -> float:
        """Moment at right angles to a fixed edge, sagging positive. place from 0 to 1 along the edge."""
        return sum(e * math.sin((n + 1) * math.pi * place) for n, e in enumerate(self.edge[side]))

    def at(self, x: float, y: float) -> tuple[float, float, float]:
        """Deflection times D, moment in the direction of a, moment in the direction of b."""
        w = wxx = wyy = 0.0
        a, b = self.a, self.b
        for n in range(1, self.terms[0] + 1, 2):
            beta = n * math.pi / b
            g, u = beta * a / 2.0, beta * (x - a / 2.0)
            even = (math.exp(u - g) + math.exp(-u - g)) / (1.0 + math.exp(-2.0 * g))
            odd = (math.exp(u - g) - math.exp(-u - g)) / (1.0 + math.exp(-2.0 * g))
            part = 4.0 * self.load / (n * math.pi) / beta**4 * math.sin(beta * y)
            shape = 1.0 - ((2.0 + g * math.tanh(g)) * even - u * odd) / 2.0
            bend = -((2.0 + g * math.tanh(g)) * even - 2.0 * even - u * odd) / 2.0
            w += part * shape
            wxx += part * beta**2 * bend
            wyy -= part * beta**2 * shape
        for s, terms in enumerate(self.edge):
            if not any(terms):
                continue
            along, across, along_place, far = (
                (b, a, y, a - x if s == 0 else x) if s < 2 else (a, b, x, b - y if s == 2 else y)
            )
            for n, value in enumerate(terms, 1):
                beta = n * math.pi / along
                shape, bend = _edge(beta, across, far)
                sine = value * math.sin(beta * along_place)
                w += sine * shape
                if s < 2:
                    wxx += sine * bend
                    wyy -= sine * beta**2 * shape
                else:
                    wyy += sine * bend
                    wxx -= sine * beta**2 * shape
        return w, -(wxx + self.nu * wyy), -(wyy + self.nu * wxx)
