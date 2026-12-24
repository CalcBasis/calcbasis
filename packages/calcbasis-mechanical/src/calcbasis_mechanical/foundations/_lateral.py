"""Laterally loaded piles: factors of JGJ 94-2008, 5.7, and the curves of IS 2911, Annex C."""

from __future__ import annotations

import math

from calcbasis import CalcError

from ._ground import _between as between

_DEPTHS = (2.4, 2.6, 2.8, 3.0, 3.5, 4.0)
_FACTORS = {
    "pinned": ((0.601, 0.639, 0.675, 0.703, 0.750, 0.768), (3.526, 3.163, 2.905, 2.727, 2.502, 2.441)),
    "fixed": ((1.045, 1.018, 0.990, 0.967, 0.934, 0.926), (1.095, 1.079, 1.055, 1.028, 0.970, 0.940)),
}


def working_width(shape: str, size: float) -> float:
    """b_0 in m: width of the soil that works against a pile (GB 50330, 13.2.6)."""
    wide = size + 1.0 if size > 1.0 else 1.5 * size + 0.5
    return 0.9 * wide if shape == "round" else wide


def deformation_factor(growth: float, width: float, rigidity: float) -> float:
    """α in 1/m from m in MN/m**4, b_0 in m and EI in kN*m**2."""
    return (1000.0 * growth * width / rigidity) ** 0.2


def head_factors(head: str, reduced: float, calc_id: str) -> tuple[float, float]:
    """ν_M and ν_x of JGJ 94, Table 5.7.2."""
    if reduced < 2.4 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: α·h = {reduced:.3g} is below 2.4, where Table 5.7.2 ends.",
            hint="So short a pile turns as a stiff body. Make it longer, or use another method.",
        )
    moment, shift = _FACTORS[head]
    return between(reduced, _DEPTHS, moment), between(reduced, _DEPTHS, shift)


def rankine_passive(angle: float) -> float:
    return math.tan(math.radians(45.0 + angle / 2.0)) ** 2


_FREE_HEIGHTS = (0.0, 0.5, 1.0, 2.0, 4.0, 6.0, 8.0, 10.0)
_FIXITY = {
    ("sand", "free"): (1.90, 1.858, 1.831, 1.805, 1.782, 1.770, 1.764, 1.762),
    ("sand", "fixed"): (2.23, 2.086, 2.008, 1.928, 1.875, 1.858, 1.848, 1.843),
    ("clay", "free"): (1.63, 1.502, 1.460, 1.409, 1.360, 1.340, 1.330, 1.326),
    ("clay", "fixed"): (2.00, 1.810, 1.676, 1.557, 1.475, 1.454, 1.453, 1.453),
}
_REDUCTION = {
    ("sand", "free"): (_FREE_HEIGHTS, (0.40, 0.485, 0.551, 0.632, 0.745, 0.820, 0.856, 0.864)),
    ("clay", "free"): (_FREE_HEIGHTS, (0.30, 0.428, 0.509, 0.618, 0.772, 0.847, 0.886, 0.900)),
    ("sand", "fixed"): ((0.0, 0.3, 0.5, 1.0, 1.4, 2.0), (0.830, 0.872, 0.897, 0.930, 0.947, 0.947)),
    ("clay", "fixed"): (
        (0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.4, 2.0),
        (0.675, 0.741, 0.798, 0.840, 0.870, 0.889, 0.924, 0.947),
    ),
}


def fixity(soil: str, head: str, height: float) -> float:
    """z_f/T or z_f/R, read from IS 2911 (Part 1/Sec 2), Fig. 4, for e/T or e/R up to 10."""
    return between(height, _FREE_HEIGHTS, _FIXITY[soil, head])


def moment_reduction(soil: str, head: str, height: float) -> float:
    """m, read from Fig. 5. The figure for fixed heads ends at 2; above that the full moment counts."""
    xs, ys = _REDUCTION[soil, head]
    return 1.0 if height > xs[-1] * (1.0 + 1e-9) else between(height, xs, ys)
