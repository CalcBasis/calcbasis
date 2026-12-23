"""Round elastic plates: on a ring or on even ground pressure, and on springs (Winkler)."""

from __future__ import annotations

import cmath
import math
from collections.abc import Sequence
from dataclasses import dataclass

from calcbasis import Source

PLATE_THEORY = Source(
    title="Bending of thin round plates (elastic theory)",
    license_status="public_domain_theory",
    note="Solved here from the plate equation for loads that are the same all round. No coefficient of a code is used.",
)
SPRING_THEORY = Source(
    title="Thin round plate on springs (Winkler), solution with Kelvin functions",
    license_status="public_domain_theory",
    note="Solved here from the plate equation, with a free edge at any radius.",
)


@dataclass(frozen=True)
class RoundPlate:
    """Plate of the radius a with a free edge. All loads together must be in balance.

    rings: radius, force on the whole ring. discs: radius, force on the whole disc. Forces are positive downward.
    A positive moment pulls at the bottom.
    """

    radius: float
    poisson: float
    rings: Sequence[tuple[float, float]]
    discs: Sequence[tuple[float, float]]

    def _slope(self, r: float) -> tuple[float, float]:
        """Slope over the radius and derivative of the slope, times the plate stiffness, without the free part."""
        ratio = turn = 0.0
        for c, force in self.rings:
            if r > c:
                size, log, part = force / (8.0 * math.pi), math.log(r / c), (c / r) ** 2
                ratio += size * (2.0 * log - 1.0 + part)
                turn += size * (2.0 * log + 1.0 - part)
        for c, force in self.discs:
            size = force / (4.0 * math.pi)
            if r <= c:
                part = (r / c) ** 2 / 4.0
                ratio += size * part
                turn += 3.0 * size * part
            else:
                log, part = math.log(r / c), (c / r) ** 2 / 4.0
                ratio += size * (log + part)
                turn += size * (log + 1.0 - part)
        return ratio, turn

    def moments(self, r: float) -> tuple[float, float]:
        """Radial and hoop moment per length at the radius r."""
        nu = self.poisson
        edge_ratio, edge_turn = self._slope(self.radius)
        free = (edge_turn + nu * edge_ratio) / (1.0 + nu)
        ratio, turn = self._slope(r)
        return (1.0 + nu) * free - turn - nu * ratio, (1.0 + nu) * free - ratio - nu * turn


def kelvin(x: float) -> tuple[complex, complex, complex, complex]:
    """ber + i bei, ker + i kei and their first derivatives."""
    turn = cmath.exp(0.25j * math.pi)
    z = x * turn
    square, term, harmonic = z * z / 4.0, 1.0 + 0j, 0.0
    i0 = s0 = i1 = s1 = 0j
    for k in range(80):
        i0 += term
        s0 += term * harmonic
        i1 += term / (k + 1.0)
        s1 += term / (k + 1.0) * (2.0 * harmonic + 1.0 / (k + 1.0))
        term *= square / (k + 1.0) ** 2
        harmonic += 1.0 / (k + 1.0)
        if abs(term) * (1.0 + harmonic) < 1e-18 * abs(i0):
            break
    i1 *= z / 2.0
    log = cmath.log(z / 2.0) + 0.5772156649015329
    k0 = s0 - log * i0
    k1 = 1.0 / z + log * i1 - z / 4.0 * s1
    return i0, k0, turn * i1, -turn * k1


@dataclass(frozen=True)
class SpringPlate:
    """Round plate with a free edge on springs, with an even load on a circle in the middle. Lengths over the
    stiffness radius; the results are for a pressure of 1 on springs of 1."""

    edge: float
    load: float
    poisson: float

    def _far(self, x: float) -> tuple[float, float, float, float]:
        """Deflection, slope, sum of curvatures and its slope for an endless plate."""
        c = self.load
        bases, near = kelvin(c), kelvin(x)
        if x <= c:
            f, d, a, b = near[0], near[2], c * bases[3].real, -c * bases[3].imag
            return (
                1.0 + a * f.real + b * f.imag,
                a * d.real + b * d.imag,
                -a * f.imag + b * f.real,
                -a * d.imag + b * d.real,
            )
        f, d, a, b = near[1], near[3], c * bases[2].real, -c * bases[2].imag
        return (
            a * f.real + b * f.imag,
            a * d.real + b * d.imag,
            -a * f.imag + b * f.real,
            -a * d.imag + b * d.real,
        )

    def _free(self) -> tuple[float, float]:
        """Shares of ber and bei that clear moment and shear at the edge."""
        x, less = self.edge, 1.0 - self.poisson
        f, _, d, _ = kelvin(x)
        _, slope, lap, turn = self._far(x)
        m1, m2 = -f.imag - less * d.real / x, f.real - less * d.imag / x
        v1, v2 = -d.imag, d.real
        m0, v0 = lap - less * slope / x, turn
        whole = m1 * v2 - m2 * v1
        return (-m0 * v2 + m2 * v0) / whole, (-m1 * v0 + m0 * v1) / whole

    def state(self, x: float) -> tuple[float, float, float]:
        """Settlement, radial and hoop moment. The moments are over the pressure times the stiffness radius squared."""
        x = max(x, 1e-6)
        a, b = self._free()
        f, _, d, _ = kelvin(x)
        w, slope, lap, _ = self._far(x)
        w += a * f.real + b * f.imag
        slope += a * d.real + b * d.imag
        lap += -a * f.imag + b * f.real
        less = 1.0 - self.poisson
        return w, -(lap - less * slope / x), -(self.poisson * lap + less * slope / x)
