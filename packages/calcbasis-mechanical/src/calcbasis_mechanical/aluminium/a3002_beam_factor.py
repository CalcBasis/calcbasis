"""mechanical/A-3002 — lateral-torsional buckling of aluminium beams (GB 50429-2007)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import BEAM, GB_NOTE, HARDENING, STRENGTH, gb50429, load, passes, perry, positive

CALC_ID = "mechanical/A-3002"


def _formula(v, ctx):
    alpha, start = BEAM[v["hardening"]]
    plain = v["modulus"] * v["design_strength"] / 1.0e6
    relative = sqrt(plain / v["critical_moment"])
    factor = perry(relative, alpha, start)
    use = v["moment"] / (factor * plain)
    passes(ctx, use, "The beam")
    return {
        "beam_factor": factor,
        "utilization": use,
        "resistance": factor * plain,
        "relative_slenderness": relative,
        "imperfection": alpha * max(0.0, relative - start),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Lateral buckling of aluminium beams (GB 50429)",
        version="1.0.0",
        summary=(
            "Stability factor φ_b and moment resistance of an aluminium beam against lateral-torsional buckling by "
            "GB 50429-2007, from the elastic critical moment and the effective section modulus."
        ),
        keywords=(
            "aluminium beam lateral torsional buckling",
            "aluminum beam stability factor",
            "unbraced aluminium beam",
            "铝合金梁 整体稳定系数",
            "铝合金受弯构件 整体稳定",
            "铝合金梁 φ_b",
        ),
        inputs=(
            HARDENING,
            STRENGTH,
            positive("critical_moment", "Elastic critical moment (A-3003).", "kN*m", "M_cr"),
            positive("modulus", "Effective section modulus at the edge in compression.", "mm**3", "W_ex"),
            load("moment", "Largest design moment about the strong axis.", "kN*m", "M_x"),
        ),
        outputs=(
            Output("beam_factor", "Stability factor.", "1", "φ_b"),
            Output("utilization", "Moment over resistance.", "1", "U"),
            Output("resistance", "Moment resistance.", "kN*m", "M_R"),
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_b", intermediate=True),
            Output("imperfection", "Imperfection factor.", "1", "η_b", intermediate=True),
        ),
        formulas=(
            "λ_b = √(W_ex·f/M_cr), η_b = α·(λ_b − λ_b0), s = 1 + η_b + λ_b²",
            "φ_b = (s − √(s² − 4·λ_b²))/(2·λ_b²), φ_b = 1 for λ_b ≤ λ_b0",
            "α = 0.20, λ_b0 = 0.36 for weak hardening; α = 0.25, λ_b0 = 0.30 for strong hardening",
            "M_R = φ_b·W_ex·f, U = M_x/M_R",
        ),
        assumptions=("The ends of the beam are held against twisting.",),
        limitations=(
            GB_NOTE,
            "The strength of the section (A-3001) is a separate check.",
            "Welds and holes away from the edge in compression do not enter here.",
        ),
        sources=(gb50429("6.2.2 and appendix C", "Stability check, stability factor and its constants."),),
        related=("mechanical/A-3003", "mechanical/A-3001", "mechanical/A-3004"),
        formula=_formula,
    )
)
