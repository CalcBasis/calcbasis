"""Shared geometry and stresses of the polygon shafts (M-2314 and M-2315).

The outline is given by its support function h(φ) = R − e·cos(n·φ): the distance from the centre to the tangent whose normal has the
direction φ. Point: x = h·cos φ − h'·sin φ, y = h·sin φ + h'·cos φ; radius of curvature h + h''.
"""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._drive import positive
from ._strength import optional

POLYGON = Source(
    title="Polygon shaft from its support function",
    license_status="own_derivation",
    note="A small turn of the shaft in the hub moves its surface against the hub by the turn times h'(φ). With a contact pressure in "
    "proportion to this approach, on the sides that move into the hub, the balance of the moments gives the largest pressure.",
)
TORSION = Source(
    title="Saint-Venant torsion of a section with n equal sides, solved with a harmonic series",
    license_status="own_derivation",
    note="The stress function is a sum of terms r^(n·k)·cos(n·k·θ) less r²/2 and vanishes on the outline (least squares at 180 points of "
    "one half side). Stress and stiffness follow from its slope and its volume.",
)


def solve(matrix: list[list[float]], right: list[float]) -> list[float]:
    """Linear equations by elimination with pivoting."""
    n = len(right)
    rows = [row[:] + [value] for row, value in zip(matrix, right, strict=True)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda j: abs(rows[j][i]))
        rows[i], rows[pivot] = rows[pivot], rows[i]
        for j in range(i + 1, n):
            factor = rows[j][i] / rows[i][i]
            for k in range(i, n + 1):
                rows[j][k] -= factor * rows[i][k]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (rows[i][n] - sum(rows[i][k] * x[k] for k in range(i + 1, n))) / rows[i][i]
    return x


def torsion(sides: int, outline: list[tuple[float, float]], terms: int) -> tuple[float, float, float, float]:
    """(area, polar moment, torsion constant, stress at the middle of a side per T/J) of a section.

    outline: points (radius, angle) of one half side with rising angle from 0, the middle of the side, to π/sides.
    """
    scale = max(r for r, _ in outline)
    points = [(r / scale, t) for r, t in outline]
    powers = [sides * k for k in range(terms)]
    basis = [[r**p * math.cos(p * t) for p in powers] for r, t in points]
    wanted = [r * r / 2.0 for r, _ in points]
    normal = [[sum(row[i] * row[j] for row in basis) for j in range(terms)] for i in range(terms)]
    c = solve(normal, [sum(row[i] * w for row, w in zip(basis, wanted, strict=True)) for i in range(terms)])

    def integral(function) -> float:
        values = [function(r, t) for r, t in points]
        return sum(
            (a + b) / 2.0 * (q[1] - p[1]) for a, b, p, q in zip(values, values[1:], points, points[1:], strict=False)
        )

    whole = 2.0 * sides
    area = whole * integral(lambda r, t: r * r / 2.0)
    polar = whole * integral(lambda r, t: r**4 / 4.0)
    lost = whole * integral(
        lambda r, t: sum(a * p * r ** (p + 2) * math.cos(p * t) / (p + 2) for a, p in zip(c, powers, strict=True))
    )
    near = points[0][0]
    slope = near - sum(a * p * near ** (p - 1) for a, p in zip(c, powers, strict=True) if p)
    return area * scale**2, polar * scale**4, (polar - lost) * scale**4, slope * scale


LOADS = (
    positive("length", "Length of the hub on the profile.", "mm", "l"),
    positive("torque", "Torque.", "N*m", "T"),
    Param(
        "bending_moment",
        "Bending moment in the shaft at the hub.",
        unit="N*m",
        symbol="M_b",
        default=0.0,
        default_reason="no bending",
        hard_min=0.0,
    ),
    optional("allowable_pressure", "Allowable pressure of the weaker part.", "MPa", "p_zul"),
    optional("yield_strength", "Yield strength of the shaft.", "MPa", "R_e"),
)


def stresses(v, ctx, out: dict, polar: float, stiffness: float, slope: float, reach: float) -> None:
    """Adds shaft stresses, safety and the check of the pressure to the results."""
    shear = 1e3 * v["torque"] / stiffness * slope
    bending = 1e3 * v["bending_moment"] / (polar / 2.0) * reach
    out.update(
        shear_stress=shear,
        bending_stress=bending,
        equivalent_stress=math.sqrt(bending**2 + 3.0 * shear**2),
        torsion_constant=stiffness,
        torsion_modulus=stiffness / slope,
    )
    if v["yield_strength"] is not None:
        out["safety"] = v["yield_strength"] / out["equivalent_stress"]
        if out["safety"] < 1.0:
            ctx.warn("shaft_yields", "The shaft yields under this load.")
    if v["allowable_pressure"] is not None:
        out["allowable_torque"] = v["torque"] * v["allowable_pressure"] / out["pressure"]
        out["length_needed"] = v["length"] * out["pressure"] / v["allowable_pressure"]
        if out["pressure"] > v["allowable_pressure"] * (1.0 + 1e-9):
            ctx.warn("pressure_high", "The pressure on the profile is above the allowable one. Take a longer hub.")
