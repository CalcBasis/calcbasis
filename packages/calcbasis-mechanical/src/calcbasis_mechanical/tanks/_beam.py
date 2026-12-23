"""Bending strength of I-shaped roof beams (rafters and girders) by AISC 360, section F2, for allowable strength design."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

from ..steel.g3001_aisc_flexure_compact_i import AISC_F2, limiting_lengths
from ._common import positive

SAFETY = 1.67
SLENDER = 300.0  # API 650, 5.10.3.3
__all__ = ["AISC_F2", "BEAM_FORMULA", "MASS", "SECTION", "SLENDER", "allowable_moment"]

BEAM_FORMULA = (
    "M_p = F_y·Z_x; L_p = 1.76·r_y·√(E/F_y); L_r from AISC 360, F2-6; M_a = M_n/1.67; "
    "M_n = M_p for L_b ≤ L_p, linear down to 0.7·F_y·S_x at L_r, F_cr·S_x beyond"
)
MASS = Param(
    "beam_mass", "Mass of the beam for each metre.", unit="kg/m", symbol="m_b", hard_min=0.0, hard_min_exclusive=True
)
SECTION = (
    positive("plastic_modulus", "Plastic section modulus, major axis.", "cm**3", "Z_x"),
    positive("elastic_section_modulus", "Elastic section modulus, major axis.", "cm**3", "S_x"),
    positive("radius_of_gyration_y", "Radius of gyration, minor axis.", "mm", "r_y"),
    positive("rts", "Effective radius of gyration r_ts of AISC 360, from the section table.", "mm", "r_ts"),
    positive("torsion_constant", "St. Venant torsion constant.", "cm**4", "J"),
    positive("flange_centre_distance", "Distance of the flange centres.", "mm", "h_o"),
    positive("yield_strength", "Minimum yield strength of the beam.", "MPa", "F_y"),
    Param(
        "elastic_modulus",
        "Modulus of elasticity.",
        unit="MPa",
        symbol="E",
        default=200000.0,
        default_reason="29,000 ksi, the value AISC 360 states for steel",
        hard_min=0.0,
        hard_min_exclusive=True,
    ),
)


def allowable_moment(calc_id: str, v: dict, unbraced: float) -> float:
    """Allowable moment in kN·m for an unbraced length in m, with a uniform moment (C_b = 1)."""
    fy, e = v["yield_strength"], v["elastic_modulus"]
    sx, j, ho, rts = (
        v["elastic_section_modulus"] * 1e3,
        v["torsion_constant"] * 1e4,
        v["flange_centre_distance"],
        v["rts"],
    )
    plastic = fy * v["plastic_modulus"] / 1e3
    if v["plastic_modulus"] < v["elastic_section_modulus"]:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the plastic section modulus is smaller than the elastic one.",
            hint="Z_x of an I section is about 1.1 to 1.2 times S_x. Check that the two are not swapped.",
        )
    lp, lr = limiting_lengths(fy, e, v["radius_of_gyration_y"], rts, j, sx, ho)
    length = unbraced * 1e3
    if length <= lp:
        return plastic / SAFETY
    residual = 0.7 * fy * sx / 1e6
    if length <= lr:
        return min(plastic, plastic - (plastic - residual) * (length - lp) / (lr - lp)) / SAFETY
    slender = length / rts
    stress = math.pi**2 * e / slender**2 * math.sqrt(1.0 + 0.078 * j / (sx * ho) * slender**2)
    return min(plastic, stress * sx / 1e6) / SAFETY
