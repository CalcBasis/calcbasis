"""mechanical/A-3102 — lateral-torsional buckling of aluminium beams (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, GAMMA_1, LATERAL, PROOF, choice, en1999, load, passes, positive, reduction

CALC_ID = "mechanical/A-3102"


def _formula(v, ctx):
    plain = v["shape_factor"] * v["elastic_modulus"] * v["proof_strength"] / 1.0e6
    relative = sqrt(plain / v["critical_moment"])
    imperfection, plateau = LATERAL[v["section_class"]]
    chi = reduction(relative, imperfection, plateau)
    resistance = chi * plain / v["gamma_m1"]
    use = v["moment"] / resistance
    passes(ctx, use, "The beam")
    return {
        "utilization": use,
        "resistance": resistance,
        "reduction_factor": chi,
        "relative_slenderness": relative,
        "section_resistance": plain / v["gamma_m1"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium beams that buckle sideways (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Reduction factor and resistance of an aluminium beam that can buckle sideways between its supports, by "
            "Eurocode 9."
        ),
        keywords=(
            "lateral torsional buckling aluminium Eurocode 9",
            "chi LT aluminum beam",
            "aluminium beam sideways buckling EN 1999",
            "欧标铝合金 梁 侧扭屈曲",
            "EN 1999 铝梁 整体稳定",
        ),
        inputs=(
            load("moment", "Largest design moment between points held sideways.", "kN*m", "M_Ed"),
            choice("section_class", "Class of the section in bending (A-1503).", "class_1_2", "class_3_4"),
            positive("elastic_modulus", "Elastic section modulus of the gross section.", "mm**3", "W_el"),
            positive(
                "shape_factor",
                "Shape factor (A-3101), no more than the plastic over the elastic modulus.",
                "1",
                "α",
                hard_max=2.0,
            ),
            positive("critical_moment", "Elastic critical moment (A-3103).", "kN*m", "M_cr"),
            PROOF,
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Buckling resistance.", "kN*m", "M_b,Rd"),
            Output("reduction_factor", "Reduction factor.", "1", "χ_LT"),
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_LT"),
            Output("section_resistance", "Resistance without buckling.", "kN*m", "M_c", intermediate=True),
        ),
        formulas=(
            "λ_LT = √(α·W_el·f_o/M_cr)",
            "φ = 0.5·(1 + α_LT·(λ_LT − λ_0) + λ_LT²)",
            "χ_LT = 1/(φ + √(φ² − λ_LT²)) ≤ 1",
            "α_LT, λ_0 = 0.10, 0.6 (class 1, 2); 0.20, 0.4 (class 3, 4)",
            "M_c = α·W_el·f_o/γ_M1, M_b,Rd = χ_LT·M_c",
        ),
        assumptions=("Bending about the strong axis.",),
        limitations=(
            EN_NOTE,
            "Not needed if the beam is held sideways over its whole length or bends about its weak axis with the load "
            "not above the shear centre.",
            "For a weld or holes at one place multiply by the factors of A-2205.",
        ),
        sources=(en1999("6.3.2", "Buckling curves and resistance of beams."),),
        related=("mechanical/A-3101", "mechanical/A-3103", "mechanical/A-2205"),
        formula=_formula,
    )
)
