"""Web panel buckling rules of GB 50017-2017 clause 6.3.3, shared by G-5011 to G-5013."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError

BENDING = {"restrained": 177.0, "free": 138.0}


def bending_factor(slenderness: float) -> float:
    """σ_cr/f of (6.3.3-3) to (6.3.3-5)."""
    if slenderness <= 0.85:
        return 1.0
    if slenderness <= 1.25:
        return 1.0 - 0.75 * (slenderness - 0.85)
    return 1.1 / slenderness**2


def local_factor(slenderness: float) -> float:
    """σ_c,cr/f of (6.3.3-13) to (6.3.3-15)."""
    if slenderness <= 0.9:
        return 1.0
    if slenderness <= 1.2:
        return 1.0 - 0.79 * (slenderness - 0.9)
    return 1.1 / slenderness**2


def local_slenderness(depth: float, thickness: float, spacing: float, epsilon: float, calc_id: str) -> float:
    """λ_n,c of (6.3.3-16) and (6.3.3-17)."""
    ratio = spacing / depth
    if not 0.5 <= ratio <= 2.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the stiffener spacing is {ratio:.2f} times the web depth. The rule for local "
            "compression covers 0.5 to 2.0. No result is returned.",
            hint="Change the stiffener spacing.",
        )
    factor = 10.9 + 13.4 * (1.83 - ratio) ** 3 if ratio <= 1.5 else 18.9 - 5.0 * ratio
    return depth / thickness / (28.0 * sqrt(factor)) / epsilon
