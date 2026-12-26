"""Solids in the NASA data: graphite, calcium carbonate and lime."""

from __future__ import annotations

import math

from ._thermo import NASA_R

# Ranges in K, each with a1 to a7, b1 and b2 of the polynomials of NASA/TP-2002-211556, appendix D.
SOLIDS = {
    "graphite": (
        (
            200.0,
            600.0,
            (
                113285.676,
                -1980.421677,
                13.65384188,
                -0.0463609644,
                0.0001021333011,
                -1.082893179e-07,
                4.47225886e-11,
                8943.85976,
                -72.9582474,
            ),
        ),
        (
            600.0,
            2000.0,
            (
                335600.441,
                -2596.528368,
                6.94884191,
                -0.00348483609,
                1.844192445e-06,
                -5.05520596e-10,
                5.75063901e-14,
                13984.12456,
                -44.7718304,
            ),
        ),
        (
            2000.0,
            6000.0,
            (
                202310.5106,
                -1138.235908,
                3.7002795,
                -0.0001833807727,
                6.34368325e-08,
                -7.06858948e-12,
                3.33543598e-16,
                5848.13485,
                -23.50925275,
            ),
        ),
    ),
    "calcium carbonate": (
        (
            200.0,
            500.0,
            (
                -13298624.25,
                250051.7168,
                -1907.177167,
                7.61666627,
                -0.0165587086,
                1.879382277e-05,
                -8.72071327e-09,
                -1271058.215,
                9957.49756,
            ),
        ),
        (500.0, 1603.0, (-258355.5736, 0.0, 11.97256363, 0.003263812299, 0.0, 0.0, 0.0, -149700.9803, -59.61133653)),
    ),
    "lime": (
        (
            200.0,
            500.0,
            (
                -4775526.94,
                90377.1142,
                -694.432081,
                2.802477174,
                -0.00612940322,
                6.9821678e-06,
                -3.24754384e-09,
                -482941.143,
                3619.04632,
            ),
        ),
        (
            500.0,
            3172.0,
            (
                -145937.644,
                0.0,
                7.174205094,
                -0.001959947129,
                1.291116374e-06,
                -2.077091735e-10,
                0.0,
                -78915.2508,
                -36.58562837,
            ),
        ),
    ),
}


def _set(name: str, t: float) -> tuple[float, ...]:
    return next((a for low, high, a in SOLIDS[name] if t <= high), SOLIDS[name][-1][2])


def solid_enthalpy(name: str, t: float) -> float:
    """Enthalpy in J/mol, with the enthalpy of formation at 298.15 K as the starting point."""
    a = _set(name, t)
    poly = t * (a[2] + t * (a[3] / 2.0 + t * (a[4] / 3.0 + t * (a[5] / 4.0 + t * a[6] / 5.0))))
    return NASA_R * (-a[0] / t + a[1] * math.log(t) + poly + a[7])


def solid_entropy(name: str, t: float) -> float:
    a = _set(name, t)
    poly = t * (a[3] + t * (a[4] / 2.0 + t * (a[5] / 3.0 + t * a[6] / 4.0)))
    return NASA_R * (-a[0] / (2.0 * t**2) - a[1] / t + a[2] * math.log(t) + poly + a[8])


def solid_gibbs(name: str, t: float) -> float:
    return solid_enthalpy(name, t) - t * solid_entropy(name, t)
