"""Pieces that the concrete calculations to ACI 318-95 share. The formulas of the code are in psi and inches."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

from ..foundations._codes import INCH, PSI, SCOPE_CODES, aci318, aci_beta, check_range, root_psi

__all__ = [
    "BENDING",
    "E_STEEL",
    "FC",
    "FT",
    "FY",
    "FY_TIE",
    "GRADE_60",
    "INCH",
    "KIP_INCH",
    "PSI",
    "SCOPE_CODES",
    "SHEAR",
    "WEIGHT",
    "WEIGHTS",
    "aci318",
    "aci_beta",
    "balanced",
    "balanced_ratio",
    "check_depth",
    "check_range",
    "grade_60_or_more",
    "modulus",
    "rectangular_moment",
    "root_psi",
    "root_stress",
    "rupture",
    "special_materials",
    "tie_yield",
    "wall_factor",
]

FT = 12.0 * INCH
KIP_INCH = 1000.0 * PSI * INCH  # one kip per inch in N/mm
BENDING = 0.90  # φ of 9.3.2.1
SHEAR = 0.85  # φ of 9.3.2.3
E_STEEL = 29.0e6 * PSI  # 8.5.2
GRADE_60 = 60000.0 * PSI
WEIGHTS = {"normal": 1.0, "sand_lightweight": 0.85, "all_lightweight": 0.75}  # 9.5.2.3 and 11.2.1.2

FC = Param(
    "concrete_strength",
    "Specified cylinder strength of the concrete, 27.6 MPa for 4000 psi.",
    unit="MPa",
    symbol="f_ck",
    hard_min=0.0,
    hard_min_exclusive=True,
)
FY = Param(
    "yield_strength",
    "Specified yield strength of the bars, 414 MPa for Grade 60.",
    unit="MPa",
    symbol="f_yk",
    hard_min=0.0,
    hard_min_exclusive=True,
)
FY_TIE = Param(
    "tie_strength",
    "Specified yield strength of the stirrups or ties. At most 60000 psi (413.7 MPa) counts.",
    unit="MPa",
    symbol="f_yv",
    default=413.7,
    default_reason="Grade 60, the most that counts",
    hard_min=200.0,
    hard_max=700.0,
)
WEIGHT = Param(
    "concrete_weight",
    "Kind of concrete: normal, sand_lightweight (light coarse aggregate with sand) or all_lightweight.",
    kind="choice",
    choices=("normal", "sand_lightweight", "all_lightweight"),
    default="normal",
    default_reason="normal weight concrete",
)


def grade_60_or_more(steel: float) -> bool:
    """True for Grade 60 and stronger bars. 413 and 414 MPa both count as Grade 60."""
    return steel >= 413.0


def tie_yield(steel: float) -> float:
    """Yield strength of shear reinforcement that counts, MPa (11.5.2)."""
    return min(steel, GRADE_60)


def root_stress(concrete: float) -> float:
    """√f'c in psi with its cap of 100 psi, as a stress in MPa (11.1.2)."""
    return root_psi(concrete) * PSI


def modulus(concrete: float) -> float:
    """E_c of 8.5.1 for normal weight concrete, MPa."""
    return 57000.0 * math.sqrt(concrete / PSI) * PSI


def rupture(concrete: float, weight: str = "normal") -> float:
    """f_r of 9.5.2.3, MPa."""
    return 7.5 * WEIGHTS[weight] * math.sqrt(concrete / PSI) * PSI


def balanced(steel: float) -> float:
    """Depth of the neutral axis over the effective depth at the balanced strain."""
    return 87000.0 / (87000.0 + steel / PSI)


def balanced_ratio(concrete: float, steel: float) -> float:
    """ρ_b of Eq. (8-1), as a plain number."""
    return 0.85 * aci_beta(concrete) * concrete / steel * balanced(steel)


def check_depth(depth: float, height: float, calc_id: str) -> None:
    if depth >= height:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: effective_depth must be below height.",
            hint="It ends at the centre of the tension bars.",
        )


def rectangular_moment(steel: float, stress: float, width: float, depth: float, concrete: float) -> float:
    """Nominal moment of a rectangle with bars on one side only, N·mm (10.2)."""
    force = steel * stress
    return force * (depth - force / (0.85 * concrete * width) / 2.0)


def special_materials(ctx, concrete: float, steel: float) -> None:
    """Warn about materials that Chapter 21 does not allow (21.2.4 and 21.2.5)."""
    if concrete < 3000.0 * PSI * (1.0 - 1e-3):
        ctx.warn(
            "weak_concrete", "Members that resist earthquakes need concrete of at least 3000 psi, 20.7 MPa (21.2.4)."
        )
    if steel > GRADE_60 * 1.01:
        ctx.warn("steel_grade", "The long bars of these members must be of Grade 60 or below (21.2.5).")


def wall_factor(ratio: float) -> float:
    """α_c of 21.6.5.3 for the ratio of height to length."""
    return 3.0 - 2.0 * (min(max(ratio, 1.5), 2.0) - 1.5)
