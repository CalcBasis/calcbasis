"""Vertical stress from loads inside elastic ground (Mindlin), for the tip and the shaft of a pile.

Lengths are over the pile length: m for the depth of the point, n for its distance from the load line.
The results are influence factors I in stress = load·I/length².
"""

from __future__ import annotations

import math

from ._ground import _panels


def _distances(m: float, n: float) -> tuple[float, float, float]:
    return math.hypot(n, m - 1.0), math.hypot(n, m + 1.0), math.hypot(n, m)


def tip(m: float, n: float, nu: float) -> float:
    """Point load at the depth 1 (GB 50007, R.0.4-5)."""
    a, b, _ = _distances(m, n)
    total = (1.0 - 2.0 * nu) * (m - 1.0) * (1.0 / a**3 - 1.0 / b**3) + 3.0 * (m - 1.0) ** 3 / a**5
    total += (3.0 * (3.0 - 4.0 * nu) * m * (m + 1.0) ** 2 - 3.0 * (m + 1.0) * (5.0 * m - 1.0)) / b**5
    total += 30.0 * m * (m + 1.0) ** 3 / b**7
    return total / (8.0 * math.pi * (1.0 - nu))


def even_shaft(m: float, n: float, nu: float) -> float:
    """Even load along the depth 0 to 1 (GB 50007, R.0.4-6, with the sign of the F**5 term as in JGJ 94, F.0.2-2)."""
    a, b, f = _distances(m, n)
    q, m2, n2 = (m / n) ** 2, m * m, n * n
    total = 2.0 * (2.0 - nu) / a - (2.0 * (2.0 - nu) + 2.0 * (1.0 - 2.0 * nu) * (q + m / n2)) / b
    total += 2.0 * (1.0 - 2.0 * nu) * q / f - n2 / a**3 - (4.0 * m2 - 4.0 * (1.0 + nu) * q * m2) / f**3
    total -= (4.0 * m * (1.0 + nu) * (m + 1.0) * ((m + 1.0) / n) ** 2 - (4.0 * m2 + n2)) / b**3
    total -= 6.0 * m2 * (m2 * m2 - n2 * n2) / n2 / f**5
    total -= 6.0 * m * (m * n2 - (m + 1.0) ** 5 / n2) / b**5
    return total / (8.0 * math.pi * (1.0 - nu))


def rising_shaft(m: float, n: float, nu: float) -> float:
    """Load that grows with the depth from 0 to 1 (GB 50007, R.0.4-7)."""
    a, b, f = _distances(m, n)
    q, m2, n2, up = (m / n) ** 2, m * m, n * n, m + 1.0
    cross = 6.0 * m * n2 * (n2 - m2)
    total = 2.0 * (2.0 - nu) / a - (2.0 * (2.0 - nu) * (4.0 * m + 1.0) - 2.0 * (1.0 - 2.0 * nu) * up * q) / b
    total -= (2.0 * (1.0 - 2.0 * nu) * m * q - 8.0 * (2.0 - nu) * m) / f + (m * n2 + (m - 1.0) ** 3) / a**3
    total -= (4.0 * nu * n2 * m + 4.0 * m**3 - 15.0 * n2 * m - 2.0 * (5.0 + 2.0 * nu) * q * up**3 + up**3) / b**3
    total -= (2.0 * (7.0 - 2.0 * nu) * m * n2 - 6.0 * m**3 + 2.0 * (5.0 + 2.0 * nu) * q * m**3) / f**3
    total -= (cross + 12.0 * q * up**5) / b**5 - (12.0 * q * m**5 + cross) / f**5
    total += 2.0 * (2.0 - nu) * math.log((a + m - 1.0) / (f + m) * (b + m + 1.0) / (f + m))
    return total / (4.0 * math.pi * (1.0 - nu))


def pile(m: float, n: float, radius: float, nu: float, count: int | None = None) -> tuple[float, float, float]:
    """The three factors for a round pile: tip load even over the base, shaft loads even around the surface."""
    away = math.hypot(max(n - radius, 0.0), max(m - 1.0, 0.0) if n < radius else m - 1.0)
    count = count or (24 if away < 6.0 * radius else 4)

    def around(load, r: float) -> float:
        if r == 0.0:
            return load(m, n, nu)
        if n == 0.0:
            return load(m, r, nu)
        return (
            _panels(lambda t: load(m, math.hypot(n - r * math.cos(t), r * math.sin(t)), nu), 0.0, math.pi, count)
            / math.pi
        )

    base = _panels(lambda r: 2.0 * r / radius**2 * around(tip, r), 0.0, radius, count)
    return base, around(even_shaft, radius), around(rising_shaft, radius)
