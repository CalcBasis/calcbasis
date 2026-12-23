"""mechanical/A-1203 — strength of aluminium in the heat-affected zone (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_1, GAMMA_2, PROOF, ULTIMATE, bad, check_strengths, en1999, positive

CALC_ID = "mechanical/A-1203"


def _formula(v, ctx):
    check_strengths(v)
    proof, ultimate = v["haz_proof_strength"], v["haz_ultimate_strength"]
    if proof > v["proof_strength"] * (1.0 + EPS) or ultimate > v["ultimate_strength"] * (1.0 + EPS):
        raise bad("The soft zone is stronger than the parent metal.", "Take both rows from the same line of table 3.2.")
    if ultimate < proof * (1.0 - EPS):
        raise bad("The tensile strength of the soft zone is below its proof strength.", "Check the two values.")
    by_proof, by_ultimate = proof / v["proof_strength"], ultimate / v["ultimate_strength"]
    local = by_ultimate * v["ultimate_strength"] / v["gamma_m2"] / (v["proof_strength"] / v["gamma_m1"])
    return {
        "haz_proof_factor": by_proof,
        "haz_ultimate_factor": by_ultimate,
        "haz_shear_strength": ultimate / sqrt(3.0),
        "local_weld_factor": min(1.0, local),
        "loss": 1.0 - by_proof,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Strength factors of the heat-affected zone in aluminium (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Factors by which the proof and tensile strength of aluminium fall beside a weld by Eurocode 9, the shear "
            "strength there, and the factor for a single weld across a member."
        ),
        keywords=(
            "HAZ softening factor Eurocode 9",
            "rho o haz rho u haz aluminium",
            "aluminum strength beside weld EN 1999",
            "欧标铝合金 热影响区 折减系数",
            "EN 1999 焊接热影响区 强度",
        ),
        inputs=(
            PROOF,
            ULTIMATE,
            positive("haz_proof_strength", "Proof strength in the soft zone, table 3.2.", "MPa", "f_o,haz"),
            positive("haz_ultimate_strength", "Tensile strength in the soft zone, table 3.2.", "MPa", "f_u,haz"),
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("haz_proof_factor", "Factor on the proof strength.", "1", "ρ_o"),
            Output("haz_ultimate_factor", "Factor on the tensile strength.", "1", "ρ_u"),
            Output("haz_shear_strength", "Characteristic shear strength in the soft zone.", "MPa", "f_v,haz"),
            Output("local_weld_factor", "Factor for one weld across the member.", "1", "ω_0"),
            Output("loss", "Share of the proof strength that is lost.", "1", "1−ρ_o", intermediate=True),
        ),
        formulas=(
            "ρ_o = f_o,haz/f_o, ρ_u = f_u,haz/f_u",
            "f_v,haz = f_u,haz/√3",
            "ω_0 = (ρ_u·f_u/γ_M2)/(f_o/γ_M1) ≤ 1",
        ),
        assumptions=("The strength is the same throughout the soft zone and jumps back at its edge.",),
        limitations=(
            EN_NOTE,
            "Alloys in temper O lose nothing, and so do those in temper F designed with the values of temper O.",
            "The values hold from 3 days after welding for 6xxx alloys and 30 days for 7xxx alloys, kept at 10 °C or "
            "more.",
            "ω_0 holds if the soft zone is no longer than the least width of the member. Otherwise use ρ_o.",
        ),
        sources=(en1999("6.1.6.2, 6.3.3.3 and 8.6.2", "Strength factors of the soft zone and of a local weld."),),
        related=("mechanical/A-1204", "mechanical/A-2205", "mechanical/A-6407"),
        formula=_formula,
    )
)
