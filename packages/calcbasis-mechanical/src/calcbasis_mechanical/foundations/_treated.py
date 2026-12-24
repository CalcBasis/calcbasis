"""Treated ground: columns in soil and what they carry (IDs C-93xx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

SCOPE = "Follows JGJ 79-2012. The standard asks for load tests on site; the formulas are for a first design."
PATTERN = Param(
    "pattern",
    "Pattern of the columns in plan.",
    kind="choice",
    choices=("triangle", "square", "rectangle"),
)
FACTORS = {"triangle": 1.05, "square": 1.13, "rectangle": 1.13}


def replacement(
    diameter: float, pattern: str, spacing: float, other: float | None, calc_id: str
) -> tuple[float, float]:
    """Diameter of the round area that one column serves, and the share of the area that the columns take (7.1.5)."""
    if (pattern == "rectangle") != (other is not None):
        raise CalcError(
            "missing_input" if other is None else "invalid_value",
            f"{calc_id}: spacing_2 belongs to the pattern rectangle.",
            hint="Give spacing_2 for a rectangle, and leave it out for a triangle or a square.",
        )
    served = FACTORS[pattern] * (spacing if other is None else math.sqrt(spacing * other))
    if min(spacing, other or spacing) < diameter:
        raise CalcError("invalid_value", f"{calc_id}: the columns overlap.", hint="Check diameter and spacing.")
    return served, (diameter / served) ** 2


def depth_gain(depth: float, unit_weight: float | None, calc_id: str) -> float:
    """Gain of the capacity from the depth of the base, with the factor 1.0 of treated ground (3.0.4)."""
    if depth <= 0.5:
        return 0.0
    if unit_weight is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: a base deeper than 0.5 m needs soil_unit_weight.",
            hint="Give the mean unit weight of the soil above the base, or set depth to 0 to leave the gain out.",
        )
    return unit_weight * (depth - 0.5)
