"""Concrete and steel grades of GB/T 50010 with the small rules that the foundation calculations share."""

from __future__ import annotations

import itertools

from ._gb import _LIBRARY, _MOHURD, _read

gb50010 = _read(
    "GB/T 50010-2010 (2015 edition with the partial revision of 2024), Standard for design of concrete structures",
    _MOHURD,
    2024,
    _LIBRARY + "2a78afff0b.html",
)
SCOPE_CONCRETE = "Follows GB/T 50010 with its partial revision of 2024, which dropped C15 concrete and HRB335 steel."
# design strength in compression and in tension, characteristic strength in tension, MPa
CONCRETE = {
    "C20": (9.6, 1.10, 1.54),
    "C25": (11.9, 1.27, 1.78),
    "C30": (14.3, 1.43, 2.01),
    "C35": (16.7, 1.57, 2.20),
    "C40": (19.1, 1.71, 2.39),
    "C45": (21.1, 1.80, 2.51),
    "C50": (23.1, 1.89, 2.64),
    "C55": (25.3, 1.96, 2.74),
    "C60": (27.5, 2.04, 2.85),
    "C65": (29.7, 2.09, 2.93),
    "C70": (31.8, 2.14, 2.99),
    "C75": (33.8, 2.18, 3.05),
    "C80": (35.9, 2.22, 3.11),
}
# characteristic yield strength, design strength, elastic modulus, MPa
STEEL = {"HPB300": (300.0, 270.0, 2.1e5), "HRB400": (400.0, 360.0, 2.0e5), "HRB500": (500.0, 435.0, 2.0e5)}
# slenderness l0/b and factor φ of Table 6.2.15, rectangular sections
STABILITY = (
    (8.0, 1.00),
    (10.0, 0.98),
    (12.0, 0.95),
    (14.0, 0.92),
    (16.0, 0.87),
    (18.0, 0.81),
    (20.0, 0.75),
    (22.0, 0.70),
    (24.0, 0.65),
    (26.0, 0.60),
    (28.0, 0.56),
    (30.0, 0.52),
    (32.0, 0.48),
    (34.0, 0.44),
    (36.0, 0.40),
    (38.0, 0.36),
    (40.0, 0.32),
    (42.0, 0.29),
    (44.0, 0.26),
    (46.0, 0.23),
    (48.0, 0.21),
    (50.0, 0.19),
)
STRAIN_WORDS = "Plane sections stay plane, and concrete carries no tension."


def cube(grade: str) -> float:
    return float(grade[1:])


def above_c50(grade: str, low: float, high: float) -> float:
    """Value low up to C50 and high at C80, linear between."""
    return low + (high - low) * max(cube(grade) - 50.0, 0.0) / 30.0


def stress_block(grade: str) -> tuple[float, float]:
    """α1 and β1 of 6.2.6."""
    return above_c50(grade, 1.0, 0.94), above_c50(grade, 0.80, 0.74)


def limit_depth(grade: str, steel: str) -> float:
    """ξ_b of equation 6.2.7-1, for steel with a yield point."""
    strain = 0.0033 - max(cube(grade) - 50.0, 0.0) * 1e-5
    _, fy, modulus = STEEL[steel]
    return stress_block(grade)[1] / (1.0 + fy / (modulus * strain))


def weak_concrete(grade: str, steel: str, ctx) -> None:
    """Lowest grades of 4.1.2 for reinforced concrete."""
    least = {"HPB300": 25.0, "HRB400": 25.0, "HRB500": 30.0}[steel]
    if cube(grade) < least:
        ctx.warn("concrete_too_weak", f"With {steel} bars, 4.1.2 asks for concrete of at least C{least:.0f}.")


def stability(slenderness: float) -> float | None:
    """φ of Table 6.2.15 for l0/b, linear between the values. None above 50."""
    if slenderness <= 8.0:
        return 1.0
    for (x0, y0), (x1, y1) in itertools.pairwise(STABILITY):
        if slenderness <= x1:
            return y0 + (y1 - y0) * (slenderness - x0) / (x1 - x0)
    return None


def side_ratio(grade: str, steel: str) -> float:
    """Smallest steel ratio of one side of a beam or a tie, Table 8.5.1."""
    return max(0.0020, 0.45 * CONCRETE[grade][1] / STEEL[steel][1])
