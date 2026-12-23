"""mechanical/A-1302 — Ramberg-Osgood stress-strain curve of aluminium (EN 1999-1-1 annex E)."""

from __future__ import annotations

from math import log

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, PROOF, YOUNG, bad, en1999, load, positive

CALC_ID = "mechanical/A-1302"


def _formula(v, ctx):
    proof, second, residual = v["proof_strength"], v["second_stress"], v["second_residual_strain"]
    exponent = v["exponent"]
    if exponent is None:
        if second is None or residual is None:
            raise bad(
                "Neither the exponent nor a second point of the curve is given.",
                "Enter exponent, or second_stress with second_residual_strain.",
            )
        if (second - proof) * (residual - 0.002) <= 0.0:
            raise bad(
                "The second point does not fit: a higher stress must leave a larger strain.",
                "Take a point away from the proof strength, such as 0.1 % residual strain.",
            )
        exponent = log(0.002 / residual) / log(proof / second)
    if exponent <= 1.0:
        raise bad("The exponent is not above 1.", "Check the second point.")
    young, stress = v["youngs_modulus"], v["stress"]
    plastic = 0.002 * (stress / proof) ** exponent
    elastic = stress / young
    slope = 1.0 / (1.0 / young + (0.002 * exponent / proof) * (stress / proof) ** (exponent - 1.0))
    if elastic + plastic > 0.05:
        ctx.warn("large_strain", "The strain is above 5 %: check it against the elongation of the alloy.")
    return {
        "strain": elastic + plastic,
        "plastic_strain": plastic,
        "exponent_used": exponent,
        "tangent_modulus": slope,
        "secant_modulus": young / (1.0 + plastic / elastic) if stress > 0.0 else young,
        "proof_strain": proof / young + 0.002,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ramberg-Osgood stress-strain curve of aluminium (EN 1999-1-1 annex E)",
        version="1.0.0",
        summary=(
            "Strain, tangent and secant modulus of an aluminium alloy at a given stress from the rounded curve of "
            "Eurocode 9 annex E, with the hardening exponent from a second point of the tensile test."
        ),
        keywords=(
            "Ramberg-Osgood aluminium",
            "aluminum stress strain curve exponent n",
            "tangent modulus aluminium",
            "strain hardening exponent proof stress",
            "Ramberg-Osgood 铝合金 应力应变",
            "铝合金 切线模量",
        ),
        inputs=(
            load("stress", "Stress at which the strain is wanted.", "MPa", "σ"),
            PROOF,
            positive("exponent", "Hardening exponent, if known.", "1", "n", required=False),
            positive("second_stress", "Stress at a second point of the curve.", "MPa", "f_x", required=False),
            positive(
                "second_residual_strain",
                "Residual strain at the second point, such as 0.001 for the 0.1 % proof stress.",
                "1",
                "ε_0x",
                hard_max=0.2,
                required=False,
            ),
            positive(
                "youngs_modulus",
                "Modulus of elasticity.",
                "MPa",
                "E",
                default=YOUNG,
                default_reason="Value of EN 1999-1-1 for all its alloys.",
            ),
        ),
        outputs=(
            Output("strain", "Total strain.", "1", "ε"),
            Output("plastic_strain", "Strain that stays after unloading.", "1", "ε_p"),
            Output("exponent_used", "Hardening exponent.", "1", "n_e"),
            Output("tangent_modulus", "Slope of the curve at the stress.", "MPa", "E_t"),
            Output("secant_modulus", "Stress over strain.", "MPa", "E_s"),
            Output("proof_strain", "Strain at the proof strength.", "1", "ε_o"),
        ),
        formulas=(
            "n_e = n, or ln(0.002/ε_0x)/ln(f_o/f_x)",
            "ε_p = 0.002·(σ/f_o)^n_e, ε = σ/E + ε_p",
            "1/E_t = 1/E + (0.002·n_e/f_o)·(σ/f_o)^(n_e − 1)",
            "E_s = σ/ε, ε_o = f_o/E + 0.002",
        ),
        assumptions=("The curve passes through 0.2 % residual strain at the proof strength.",),
        limitations=(
            EN_NOTE,
            "Pick the second point in the range of strain you need: 0.1 % residual strain for elastic work, the "
            "tensile strength for large plastic strains.",
            "The exponent n_p of table 3.2 is meant for plastic analysis. Do not use it for small strains.",
        ),
        sources=(
            en1999("annex E, E.2.2.2", "Rounded stress-strain curve and its exponent; the moduli follow from it."),
        ),
        related=("mechanical/A-1503", "mechanical/A-2202"),
        formula=_formula,
    )
)
