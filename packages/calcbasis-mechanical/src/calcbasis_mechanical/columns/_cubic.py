"""Cubic equations of state of Soave-Redlich-Kwong and Peng-Robinson for pure substances and mixtures.

Pressures in kPa, molar volumes in m³/kmol, energies in kJ/kmol = J/mol, temperatures in K.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from calcbasis import Source

from ._common import R_GAS

SRK = Source(
    title="Equilibrium constants from a modified Redlich-Kwong equation of state",
    publisher="G. Soave, Chemical Engineering Science 27, 1197-1203",
    year=1972,
    license_status="method_cited",
    url="https://doi.org/10.1016/0009-2509(72)80096-4",
    note="Constants checked against the documentation of the open-source library thermo.",
)
PR = Source(
    title="A new two-constant equation of state",
    publisher="D.-Y. Peng, D. B. Robinson, Industrial & Engineering Chemistry Fundamentals 15, 59-64",
    year=1976,
    license_status="method_cited",
    url="https://doi.org/10.1021/i160057a011",
    note="Constants checked against the documentation of the open-source library thermo.",
)


@dataclass(frozen=True)
class Model:
    """P = R·T/(v − b) − a/[(v + ε·b)·(v + σ·b)], with a = Ω_a·R²·T_c²/P_c·α and b = Ω_b·R·T_c/P_c."""

    epsilon: float
    sigma: float
    omega_a: float
    omega_b: float
    slope: tuple[float, float, float]


_CUBE = 2.0 ** (1.0 / 3.0)
_X = (-1.0 + (6.0 * math.sqrt(2.0) + 8.0) ** (1.0 / 3.0) - (6.0 * math.sqrt(2.0) - 8.0) ** (1.0 / 3.0)) / 3.0
MODELS = {
    "peng_robinson": Model(
        1.0 - math.sqrt(2.0),
        1.0 + math.sqrt(2.0),
        8.0 * (5.0 * _X + 1.0) / (49.0 - 37.0 * _X),
        _X / (_X + 3.0),
        (0.37464, 1.54226, -0.26992),
    ),
    "soave_redlich_kwong": Model(0.0, 1.0, 1.0 / (9.0 * (_CUBE - 1.0)), (_CUBE - 1.0) / 3.0, (0.480, 1.574, -0.176)),
}


@dataclass(frozen=True)
class Mixture:
    """The mixture at a temperature: a, its slope da/dT, b, and what each component adds."""

    model: Model
    t: float
    a: float
    slope: float
    b: float
    pull: tuple[float, ...]
    size: tuple[float, ...]


def mix(model: Model, parts, k, t: float) -> Mixture:
    """parts holds (z, T_c, P_c, ω) of each component; k[i][j] are the interaction parameters."""
    roots, slopes, sizes = [], [], []
    for _, tc, pc, omega in parts:
        m = model.slope[0] + model.slope[1] * omega + model.slope[2] * omega**2
        scale = math.sqrt(model.omega_a / pc) * R_GAS * tc
        roots.append(scale * (1.0 + m * (1.0 - math.sqrt(t / tc))))
        slopes.append(-scale * m / (2.0 * math.sqrt(t * tc)))
        sizes.append(model.omega_b * R_GAS * tc / pc)
    n, z = range(len(parts)), [part[0] for part in parts]
    pull = [sum(z[j] * abs(roots[i] * roots[j]) * (1.0 - k[i][j]) for j in n) for i in n]
    a = sum(z[i] * pull[i] for i in n)
    slope = 0.0
    for i in n:
        for j in n:
            sign = 1.0 if roots[i] * roots[j] >= 0.0 else -1.0
            turn = slopes[i] * roots[j] + slopes[j] * roots[i]
            slope += z[i] * z[j] * (1.0 - k[i][j]) * sign * turn
    return Mixture(model, t, a, slope, sum(q * b for q, b in zip(z, sizes, strict=True)), tuple(pull), tuple(sizes))


def factors(m: Mixture, pressure: float) -> tuple[float, ...]:
    """The real compressibility factors above B in rising order: one, or liquid, unstable and vapour."""
    a, b = m.a * pressure / (R_GAS * m.t) ** 2, m.b * pressure / (R_GAS * m.t)
    e, s = m.model.epsilon, m.model.sigma
    c2 = (e + s - 1.0) * b - 1.0
    c1 = a + b**2 * (e * s - e - s) - b * (e + s)
    c0 = -(a * b + e * s * b**2 * (1.0 + b))
    q, r = (c2**2 - 3.0 * c1) / 9.0, (2.0 * c2**3 - 9.0 * c2 * c1 + 27.0 * c0) / 54.0
    if r * r < q**3:
        angle = math.acos(max(-1.0, min(1.0, r / math.sqrt(q**3))))
        turns = (0.0, 2.0 * math.pi, -2.0 * math.pi)
        found = [-2.0 * math.sqrt(q) * math.cos((angle + turn) / 3.0) - c2 / 3.0 for turn in turns]
    else:
        big = -math.copysign((abs(r) + math.sqrt(r * r - q**3)) ** (1.0 / 3.0), r)
        found = [big + (q / big if big else 0.0) - c2 / 3.0]
    polished = []
    for x in found:
        for _ in range(4):
            steep = (3.0 * x + 2.0 * c2) * x + c1
            if steep:
                step = (((x + c2) * x + c1) * x + c0) / steep
                x -= step if abs(step) < 0.1 * abs(x) else 0.0
        if x > b:
            polished.append(x)
    return tuple(sorted(polished))


def _spread(m: Mixture, z: float, b: float) -> float:
    return math.log((z + m.model.sigma * b) / (z + m.model.epsilon * b)) / (m.model.sigma - m.model.epsilon)


def log_fugacity(m: Mixture, pressure: float, z: float) -> tuple[float, ...]:
    """ln φ_i of every component."""
    b = m.b * pressure / (R_GAS * m.t)
    q, spread = m.a / (m.b * R_GAS * m.t), _spread(m, z, b)
    return tuple(
        size / m.b * (z - 1.0) - math.log(z - b) - q * (2.0 * pull / m.a - size / m.b) * spread
        for pull, size in zip(m.pull, m.size, strict=True)
    )


def residual_enthalpy(m: Mixture, pressure: float, z: float) -> float:
    """H − H(ideal gas) in J/mol."""
    b = m.b * pressure / (R_GAS * m.t)
    return R_GAS * m.t * (z - 1.0) + (m.t * m.slope - m.a) / m.b * _spread(m, z, b)
