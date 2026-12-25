"""mechanical/A-2202 — reduction factor for flexural buckling of aluminium members (EN 1999-1-1)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import (
    CLASS,
    EN_NOTE,
    EPS,
    FLEXURAL,
    PROOF,
    YOUNG,
    bad,
    choice,
    en1999,
    need,
    positive,
    reduction,
)

CALC_ID = "mechanical/A-2202"
LENGTHS = {  # table 6.8
    "both_ends_fixed": 0.7,
    "one_fixed_one_pinned": 0.85,
    "both_ends_pinned": 1.0,
    "both_fixed_one_can_sway": 1.25,
    "fixed_and_partly_fixed_can_sway": 1.5,
    "cantilever": 2.1,
}


def _formula(v, ctx):
    if v["effective_area"] is not None and v["effective_area"] > v["area"] * (1.0 + EPS):
        raise bad("The effective area is above the gross area.", "Check the two areas.")
    factor = need(v, "length_factor", "ends = own_factor") if v["ends"] == "own_factor" else LENGTHS[v["ends"]]
    length = factor * v["length"]
    slenderness = length / v["radius_of_gyration"]
    share = (v["effective_area"] or v["area"]) / v["area"]
    relative = slenderness / pi * sqrt(share * v["proof_strength"] / YOUNG)
    imperfection, plateau = FLEXURAL[v["buckling_class"]]
    chi = reduction(relative, imperfection, plateau)
    return {
        "reduction_factor": chi,
        "relative_slenderness": relative,
        "buckling_length": length,
        "slenderness": slenderness,
        "critical_force": pi**2 * YOUNG * v["area"] / slenderness**2 / 1.0e3,
        "length_factor_used": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reduction factor for flexural buckling of aluminium (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Buckling length, relative slenderness and reduction factor of an aluminium strut by Eurocode 9 for "
            "buckling classes A and B."
        ),
        keywords=(
            "chi flexural buckling aluminium Eurocode 9",
            "aluminum buckling curve class A B",
            "buckling length factor aluminium table 6.8",
            "欧标铝合金 弯曲屈曲 折减系数",
            "EN 1999 屈曲曲线 计算长度系数",
        ),
        inputs=(
            positive("length", "Length between points held sideways; for a cantilever its length.", "mm", "L"),
            choice("ends", "How the ends are held in the plane of buckling.", *LENGTHS, "own_factor"),
            positive("length_factor", "Your own buckling length factor.", "1", "k", required=False),
            positive("radius_of_gyration", "Radius of gyration of the gross section.", "mm", "i"),
            positive("area", "Gross area.", "mm**2", "A"),
            positive(
                "effective_area", "Effective area of a class 4 section (A-1605).", "mm**2", "A_eff", required=False
            ),
            CLASS,
            PROOF,
        ),
        outputs=(
            Output("reduction_factor", "Reduction factor for buckling.", "1", "χ"),
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_r"),
            Output("buckling_length", "Buckling length.", "mm", "L_cr"),
            Output("slenderness", "Buckling length over radius of gyration.", "1", "λ"),
            Output("critical_force", "Elastic critical force.", "kN", "N_cr"),
            Output("length_factor_used", "Buckling length factor.", "1", "k_u", intermediate=True),
        ),
        formulas=(
            "k_u = 0.7, 0.85, 1.0, 1.25, 1.5, 2.1 in the order of the choices of ends, or k",
            "L_cr = k_u·L, λ = L_cr/i, N_cr = π²·E·A/λ²",
            "λ_r = λ/π·√(A_eff·f_o/(A·E))",
            "φ = 0.5·(1 + α·(λ_r − λ_0) + λ_r²), χ = 1/(φ + √(φ² − λ_r²)) ≤ 1",
            "α, λ_0 = 0.20, 0.10 (class A); 0.32, 0.00 (class B)",
        ),
        assumptions=("E = 70000 MPa. The factors for fixed ends allow for some give in the joints.",),
        limitations=(
            EN_NOTE,
            "Open sections can twist as they buckle. Check them with A-2204 as well.",
            "The factors are for bare members. For frames work out the buckling length from the frame.",
        ),
        sources=(en1999("6.3.1.2, 6.3.1.3, tables 6.6 and 6.8", "Buckling curves and buckling length factors."),),
        related=("mechanical/A-2203", "mechanical/A-2204", "mechanical/A-1605"),
        formula=_formula,
    )
)
