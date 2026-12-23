"""Saint-Venant torsion of a shaft with equal, symmetric teeth, by boundary elements in the plane W = z^N."""

from __future__ import annotations

import cmath
import math
from typing import NamedTuple


class Section(NamedTuple):
    """Properties of the section for a twist G·θ' = 1."""

    torsion_constant: float
    area: float
    peak: float  # highest boundary stress over G·θ'
    peak_radius: float
    points: tuple[tuple[float, float, float], ...]  # radius, polar angle, stress over G·θ'


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(a[k][i]))
        if p != i:
            a[i], a[p], b[i], b[p] = a[p], a[i], b[p], b[i]
        top, lead = a[i], a[i][i]
        for k in range(i + 1, n):
            row = a[k]
            f = row[i] / lead
            if f:
                for c in range(i + 1, n):
                    row[c] -= f * top[c]
                b[k] -= f * b[i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        row = a[i]
        x[i] = (b[i] - sum(row[c] * x[c] for c in range(i + 1, n))) / row[i]
    return x


def _segment(p: complex, a: complex, b: complex) -> tuple[float, float]:
    """(integral of ln|W − p| along a straight element, angle under which p, which is not on it, sees it)."""
    d = b - a
    size = abs(d)
    unit = d / size
    u, v = (a - p) / unit, (b - p) / unit
    s0, s1, h = u.real, v.real, u.imag
    r0, r1 = abs(u), abs(v)
    angle = math.atan2(s1, abs(h)) - math.atan2(s0, abs(h))
    part = s1 * math.log(r1) - s0 * math.log(r0) - (s1 - s0) + abs(h) * angle
    return part, -math.copysign(angle, h)


def torsion(boundary: list[complex], teeth: int, bore: float = 0.0) -> Section:
    """Torsion of a section from the boundary of half a tooth.

    The points run from the middle of a tooth (polar angle 0) to the middle of a space (polar angle π/N). With W = z^N all teeth
    fall on each other and the harmonic function ψ (ψ = r²/2 on the outer edge) lives in one simple region. The other half of the
    tooth enters by reflection, the bore of radius b by the image point b^(2N)/conj(W).
    """
    n = float(teeth)
    base = min(abs(z) for z in boundary)
    polar = [(math.log(abs(z) / base), cmath.phase(z)) for z in boundary]
    polar[0], polar[-1] = (polar[0][0], 0.0), (polar[-1][0], math.pi / n)
    w = [math.exp(n * g) * cmath.exp(1j * n * t) for g, t in polar]
    w[0], w[-1] = complex(w[0].real, 0.0), complex(w[-1].real, 0.0)
    shift = -math.log(4.0 * max(abs(x) for x in w))  # keeps the equations far from the scale without a unique solution
    hole = (bore / base) ** (2.0 * n)
    count = len(w) - 1
    mid = [(w[i] + w[i + 1]) / 2.0 for i in range(count)]
    size = [abs(w[i + 1] - w[i]) for i in range(count)]
    out = [(w[i + 1] - w[i]) / size[i] * -1j for i in range(count)]  # outward normal, the edge runs anticlockwise
    radius = [base * abs(m) ** (1.0 / n) for m in mid]
    psi = [r * r / 2.0 for r in radius]
    gauss = (0.5 - 0.5 / math.sqrt(3.0), 0.5 + 0.5 / math.sqrt(3.0))
    matrix, right = [], []
    for i, p in enumerate(mid):
        row, known = [], -math.pi * psi[i]
        for j in range(count):
            a, b = w[j], w[j + 1]
            l1, g1 = (size[j] * (math.log(size[j] / 2.0) - 1.0), 0.0) if i == j else _segment(p, a, b)
            l2, g2 = _segment(p, b.conjugate(), a.conjugate())
            total, angle = l1 + l2 + 2.0 * shift * size[j], g1 + g2
            if hole > 1e-12:
                for t in gauss:
                    x = a + t * (b - a)
                    for y in (p, p.conjugate()):  # the reflected element sees p as this one sees its mirror point
                        f = 1.0 - hole / (y.conjugate() * x)
                        total -= math.log(abs(f)) * size[j] / 2.0
                        slope = hole / (y.conjugate() * x * x) / f  # derivative of ln f
                        angle -= (slope * out[j]).real * size[j] / 2.0
            row.append(total)
            known += psi[j] * angle
        matrix.append(row)
        right.append(known)
    flow = _solve(matrix, right)
    area = polar_moment = loss = 0.0
    points = []
    for j in range(count):
        a, b, r = w[j], w[j + 1], radius[j]
        turn = cmath.phase(b / a) / n
        ends = (base * abs(a) ** (1.0 / n), base * abs(b) ** (1.0 / n))
        area += (ends[0] ** 2 + 4.0 * r * r + ends[1] ** 2) / 12.0 * turn
        polar_moment += (ends[0] ** 4 + 4.0 * r**4 + ends[1] ** 4) / 24.0 * turn
        loss += psi[j] * flow[j] * size[j]
        steep = flow[j] * n * abs(mid[j]) / r
        stress = r * (out[j] * mid[j].conjugate()).real / abs(mid[j]) - steep
        points.append((r, cmath.phase(mid[j]) / n, stress))
    both = 2.0 * n
    k = max(range(count), key=lambda q: points[q][2])
    peak = points[k][2]
    if 0 < k < count - 1:  # parabola through the highest value and its neighbours
        x = [
            abs(cmath.rect(*points[q][:2]) - cmath.rect(*points[k][:2])) * (1 if q > k else -1) for q in (k - 1, k + 1)
        ]
        y = [points[q][2] - peak for q in (k - 1, k + 1)]
        bend = (y[0] / x[0] - y[1] / x[1]) / (x[0] - x[1])
        rise = y[0] / x[0] - bend * x[0]
        if bend < 0.0:
            peak -= rise * rise / (4.0 * bend)
    return Section(
        both * (polar_moment - loss) - math.pi * bore**4 / 2.0,
        both * area - math.pi * bore**2,
        peak,
        points[k][0],
        tuple(points),
    )
