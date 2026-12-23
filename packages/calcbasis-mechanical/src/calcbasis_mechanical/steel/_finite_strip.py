"""Elastic buckling of a thin-walled open section by the semi-analytical finite strip method, own derivation.

Every strip has two edges with four displacements: in plane across the strip, along the member, out of plane, and the
rotation. Across the strip the plane displacements are linear and the deflection is cubic; along the member they follow
one half sine wave. The section is one chain of strips, so the matrices have a half band of eight.
"""

from __future__ import annotations

import math

Point = tuple[float, float]
_IN, _OUT = math.sqrt(3 / 7 - 2 / 7 * math.sqrt(6 / 5)), math.sqrt(3 / 7 + 2 / 7 * math.sqrt(6 / 5))
_W_IN, _W_OUT = (18 + math.sqrt(30)) / 72, (18 - math.sqrt(30)) / 72
GAUSS = (
    ((1 - _OUT) / 2, _W_OUT),
    ((1 - _IN) / 2, _W_IN),
    ((1 + _IN) / 2, _W_IN),
    ((1 + _OUT) / 2, _W_OUT),
)


def _strip(b, t, k, e, nu, s1, s2):
    """Elastic and geometric stiffness of one strip in its own axes."""
    c, g = e / (1 - nu * nu), e / 2 / (1 + nu)
    bend, twist = c * t**3 / 12, g * t**3 / 12
    stiff = [[0.0] * 8 for _ in range(8)]
    geo = [[0.0] * 8 for _ in range(8)]
    for x, weight in GAUSS:
        area = weight * b
        n1, n2, d = 1 - x, x, 1 / b
        across = (-d, 0, 0, 0, d, 0, 0, 0)
        along = (0, -k * n1, 0, 0, 0, -k * n2, 0, 0)
        shear = (k * n1, -d, 0, 0, k * n2, d, 0, 0)
        h0 = (1 - 3 * x**2 + 2 * x**3, b * (x - 2 * x**2 + x**3), 3 * x**2 - 2 * x**3, b * (x**3 - x**2))
        h1 = ((6 * x**2 - 6 * x) / b, 1 - 4 * x + 3 * x**2, (6 * x - 6 * x**2) / b, 3 * x**2 - 2 * x)
        h2 = ((12 * x - 6) / b**2, (6 * x - 4) / b, (6 - 12 * x) / b**2, (6 * x - 2) / b)
        cx = (0, 0, -h2[0], -h2[1], 0, 0, -h2[2], -h2[3])
        cy = (0, 0, k * k * h0[0], k * k * h0[1], 0, 0, k * k * h0[2], k * k * h0[3])
        cxy = (0, 0, 2 * k * h1[0], 2 * k * h1[1], 0, 0, 2 * k * h1[2], 2 * k * h1[3])
        u, v, w = (n1, 0, 0, 0, n2, 0, 0, 0), (0, n1, 0, 0, 0, n2, 0, 0), (0, 0, h0[0], h0[1], 0, 0, h0[2], h0[3])
        load = area * t * k * k * (s1 + (s2 - s1) * x)
        for i in range(8):
            for j in range(8):
                plane = across[i] * across[j] + along[i] * along[j]
                plane += nu * (across[i] * along[j] + along[i] * across[j])
                plate = cx[i] * cx[j] + cy[i] * cy[j] + nu * (cx[i] * cy[j] + cy[i] * cx[j])
                stiff[i][j] += area * (
                    t * (c * plane + g * shear[i] * shear[j]) + bend * plate + twist * cxy[i] * cxy[j]
                )
                geo[i][j] += load * (u[i] * u[j] + v[i] * v[j] + w[i] * w[j])
    return stiff, geo


def _assemble(points: list[Point], t, stress: list[float], k, e, nu):
    """Lower half bands: entry [i][q] is row i, column i − q."""
    n = 4 * len(points)
    bands = [[[0.0] * 8 for _ in range(n)] for _ in range(2)]
    for m in range(len(points) - 1):
        (x1, y1), (x2, y2) = points[m], points[m + 1]
        b = math.dist(points[m], points[m + 1])
        co, si = (x2 - x1) / b, (y2 - y1) / b
        turn = [[0.0] * 8 for _ in range(8)]
        for q in (0, 4):
            turn[q][q], turn[q][q + 2], turn[q + 1][q + 1] = co, si, 1.0
            turn[q + 2][q], turn[q + 2][q + 2], turn[q + 3][q + 3] = -si, co, 1.0
        for local, band in zip(_strip(b, t, k, e, nu, stress[m], stress[m + 1]), bands, strict=True):
            half = [[sum(row[p] * turn[p][j] for p in range(8)) for j in range(8)] for row in local]
            for i in range(8):
                for j in range(i + 1):
                    band[4 * m + i][i - j] += sum(turn[p][i] * half[p][j] for p in range(8))
    return bands


def _modes_below(stiff, geo, factor) -> int:
    """Number of buckling modes below the load factor: negative pivots of K − factor·K_g."""
    rows, pivots, negative = [], [], 0
    for i, (a, g) in enumerate(zip(stiff, geo, strict=True)):
        m = min(i, 7)
        row = [0.0] * 8
        for q in range(m, 0, -1):
            s, other = a[q] - factor * g[q], rows[i - q]
            for r in range(q + 1, m + 1):
                s -= row[r] * other[r - q]
            row[q] = s
        pivot = a[0] - factor * g[0]
        for q in range(1, m + 1):
            ratio = row[q] / pivots[i - q]
            pivot -= ratio * row[q]
            row[q] = ratio
        pivots.append(pivot or 1e-300)
        rows.append(row)
        negative += pivot < 0.0
    return negative


def load_factor(points, t, stress, length, e, nu, guess: float = 1.0, tol: float = 1e-3) -> float:
    """Least positive factor on ``stress`` (compression positive) that buckles the section in this half-wavelength."""
    stiff, geo = _assemble(points, t, stress, math.pi / length, e, nu)
    low = high = guess
    if _modes_below(stiff, geo, guess):
        while _modes_below(stiff, geo, low):
            high, low = low, low / 1.25
    else:
        while not _modes_below(stiff, geo, high):
            low, high = high, high * 1.25
    while high - low > tol * high:
        middle = (low + high) / 2
        if _modes_below(stiff, geo, middle):
            high = middle
        else:
            low = middle
    return (low + high) / 2


def channel(depth, flange, lip, t, radius) -> list[Point]:
    """Midline of a lipped channel, or of a plain channel if lip is 0, from the top free edge to the bottom one."""
    h, r = depth - t, radius + t / 2
    b = flange - (t if lip else t / 2)
    top: list[Point] = []

    def line(p, q, n):
        start = 1 if top else 0
        top.extend((p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(start, n + 1))

    def corner(cx, cy, first):
        for i in range(1, 4):
            a = math.radians(first + 30 * i)
            top.append((cx + r * math.cos(a), cy + r * math.sin(a)))

    if lip:
        line((b, h / 2 - lip + t / 2), (b, h / 2 - r), 2)
        corner(b - r, h / 2 - r, 0)
        line((b - r, h / 2), (r, h / 2), 4)
    else:
        line((b, h / 2), (r, h / 2), 5)
    corner(r, h / 2 - r, 90)
    line((0.0, h / 2 - r), (0.0, 0.0), 5)
    return top + [(x, -y) for x, y in reversed(top[:-1])]


def signature(points, t, stress, first, last, e, nu) -> list[tuple[float, float]]:
    """Load factor against half-wavelength, lengths in steps of 18 %."""
    curve, length, factor = [], first, 1.0
    while length < last:
        factor = load_factor(points, t, stress, length, e, nu, factor)
        curve.append((length, factor))
        length *= 1.18
    return curve


def refine(curve, i, points, t, stress, e, nu) -> tuple[float, float]:
    """Minimum near point i of the curve, from a parabola through three points in logarithms."""
    a, b, c = (math.log(curve[j][1]) for j in (i - 1, i, i + 1))
    shift = 0.5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c > 0 else 0.0
    length = curve[i][0] * 1.18**shift
    return length, load_factor(points, t, stress, length, e, nu, curve[i][1], 1e-6)
