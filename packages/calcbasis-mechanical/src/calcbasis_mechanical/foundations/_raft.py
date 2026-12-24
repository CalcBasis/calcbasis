"""Sources and the beam on independent springs that the raft calculations share."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from calcbasis import CalcError

from ._gb import _read

is2950 = _read(
    "IS 2950 (Part 1):1981, Code of practice for design and construction of raft foundations, Part 1, Design",
    "Bureau of Indian Standards",
    1981,
    "https://law.resource.org/pub/in/bis/S03/is.2950.1.1981.pdf",
)
is9214 = _read(
    "IS 9214:1979, Method of determination of modulus of subgrade reaction (K-value) of soils in field",
    "Bureau of Indian Standards",
    1979,
    "https://law.resource.org/pub/in/bis/S03/is.9214.1979.pdf",
)
SPRINGS = "The soil acts as separate springs: the pressure at a point depends only on the settlement at that point."

State = tuple[float, float, float]  # settlement, moment, shear


def _solve(a: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with pivoting, after scaling the columns."""
    n = len(b)
    scale = [max(abs(a[i][j]) for i in range(n)) for j in range(n)]
    m = [[a[i][j] / scale[j] for j in range(n)] + [b[i]] for i in range(n)]
    for k in range(n):
        p = max(range(k, n), key=lambda i: abs(m[i][k]))
        m[k], m[p] = m[p], m[k]
        for i in range(k + 1, n):
            f = m[i][k] / m[k][k]
            for j in range(k, n + 1):
                m[i][j] -= f * m[k][j]
    x = [0.0] * n
    for k in reversed(range(n)):
        x[k] = (m[k][n] - sum(m[k][j] * x[j] for j in range(k + 1, n))) / m[k][k]
    return [x[j] / scale[j] for j in range(n)]


@dataclass(frozen=True)
class SpringBeam:
    """Free beam of the stiffness ei (kN m2) on springs k (kN/m2 per metre of beam). Lengths in m, loads in kN.

    points: place, load, moment (positive when it presses the right side down).
    strips: start, end, load per metre. A positive bending moment pulls at the bottom.
    """

    length: float
    ei: float
    k: float
    points: Sequence[tuple[float, float, float]]
    strips: Sequence[tuple[float, float, float]]

    @property
    def lam(self) -> float:
        return (self.k / (4.0 * self.ei)) ** 0.25

    def endless(self, x: float, right: bool) -> State:
        """State of a beam without ends. right tells on which side of a load at x the state is wanted."""
        lam, k = self.lam, self.k
        y = moment = shear = 0.0

        def side(a: float) -> float:
            return 1.0 if x > a or (x == a and right) else -1.0

        for a, load, turn in self.points:
            u, s = lam * abs(x - a), side(a)
            e, c, n = math.exp(-u), math.cos(u), math.sin(u)
            y += load * lam / (2.0 * k) * e * (c + n) + s * turn * lam**2 / k * e * n
            moment += load / (4.0 * lam) * e * (c - n) + s * turn / 2.0 * e * c
            shear += -s * load / 2.0 * e * c - turn * lam / 2.0 * e * (c + n)
        for a, b, w in self.strips:
            for end, way in ((a, 1.0), (b, -1.0)):
                u, s = lam * abs(x - end), side(end)
                e, c, n = math.exp(-u), math.cos(u), math.sin(u)
                y += way * w / (2.0 * k) * s * (1.0 - e * c)
                moment += way * s * w / (4.0 * lam**2) * e * n
                shear += way * w / (4.0 * lam) * e * (c - n)
        return y, moment, shear

    def decaying(self, x: float) -> list[State]:
        """Four states without load: two fade from the left end, two from the right end. Each has the size 1."""
        lam, stiff = self.lam, 2.0 * self.ei * self.lam**2
        out: list[State] = []
        for u, s in ((lam * x, 1.0), (lam * (self.length - x), -1.0)):
            e, c, n = math.exp(-u), math.cos(u), math.sin(u)
            # y = e cos u: y'' = 2 lam2 e sin u, M = -EI y'', V = dM/dx
            out.append((e * c, -stiff * e * n, -s * stiff * lam * e * (c - n)))
            out.append((e * n, stiff * e * c, -s * stiff * lam * e * (c + n)))
        return out

    def factors(self) -> list[float]:
        """Sizes of the four states that clear moment and shear at both ends."""
        rows, right = [], []
        for x, inside in ((0.0, True), (self.length, False)):
            # Loads that stand on the end itself belong to the beam, so look from outside.
            first, states = self.endless(x, not inside), self.decaying(x)
            for i, size in ((1, 2.0 * self.ei * self.lam**2), (2, 2.0 * self.ei * self.lam**3)):
                rows.append([s[i] / size for s in states])
                right.append(-first[i] / size)
        return _solve(rows, right)

    def state(self, x: float, sizes: Sequence[float], right: bool = True) -> State:
        """Settlement in m, moment in kN m and shear in kN."""
        first, states = self.endless(x, right), self.decaying(x)
        y, moment, shear = (first[i] + sum(f * s[i] for f, s in zip(sizes, states, strict=True)) for i in range(3))
        return y, moment, shear


def on_the_beam(x: float, length: float, what: str, calc_id: str) -> None:
    if not -1e-12 <= x <= length * (1.0 + 1e-12):
        raise CalcError(
            "invalid_value",
            f"{calc_id}: {what} at {x:g} m is not on the beam of {length:g} m.",
            hint="Measure all places from the left end of the beam.",
        )
