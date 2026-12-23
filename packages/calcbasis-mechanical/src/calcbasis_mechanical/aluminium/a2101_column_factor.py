"""mechanical/A-2101 — buckling factor of aluminium columns (GB 50429-2007)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._gb50429 import COLUMN, EPS, GB_NOTE, HARDENING, PROOF, YOUNG, gb50429, load, perry

CALC_ID = "mechanical/A-2101"


def _formula(v, ctx):
    slenderness, proof = v["slenderness"], v["proof_strength"]
    alpha, start = COLUMN[v["hardening"]]
    relative = slenderness / pi * sqrt(proof / YOUNG)
    entry = slenderness * sqrt(proof / 240.0)
    if entry > 150.0 * (1.0 + EPS):
        ctx.warn("beyond_table", f"λ·√(f_02/240) = {entry:.0f} is beyond the end of the tables of the code, 150.")
    factor = perry(relative, alpha, start)
    return {
        "column_factor": factor,
        "buckling_stress": factor * proof,
        "relative_slenderness": relative,
        "table_entry": entry,
        "imperfection": alpha * max(0.0, relative - start),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Buckling factor of aluminium columns (GB 50429)",
        version="1.0.0",
        summary=(
            "Stability factor φ of an aluminium column in axial compression from its slenderness, for alloys with weak "
            "and strong hardening, by appendix B of GB 50429-2007."
        ),
        keywords=(
            "aluminium column buckling curve",
            "aluminum buckling reduction factor",
            "stability factor aluminium column",
            "铝合金 轴心受压稳定系数",
            "铝合金柱 φ 系数",
            "弱硬化 强硬化 稳定系数表",
        ),
        inputs=(
            load("slenderness", "Slenderness, buckling length over radius of gyration.", "1", "λ"),
            PROOF,
            HARDENING,
        ),
        outputs=(
            Output("column_factor", "Stability factor.", "1", "φ"),
            Output("buckling_stress", "Stability factor times the proof strength.", "MPa", "σ_b"),
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_r"),
            Output("table_entry", "Value to enter the tables of the code with.", "1", "λ_t", intermediate=True),
            Output("imperfection", "Imperfection factor.", "1", "η_0", intermediate=True),
        ),
        formulas=(
            "λ_r = (λ/π)·√(f_02/E), λ_t = λ·√(f_02/240 MPa)",
            "η_0 = α·(λ_r − λ_r0), s = 1 + η_0 + λ_r²",
            "φ = (s − √(s² − 4·λ_r²))/(2·λ_r²), φ = 1 for λ_r ≤ λ_r0",
            "α = 0.20, λ_r0 = 0.15 for weak hardening; α = 0.35, λ_r0 = 0.10 for strong hardening",
            "σ_b = φ·f_02",
        ),
        assumptions=("E = 70000 MPa.",),
        limitations=(
            GB_NOTE,
            "Welds, local buckling and sections with one axis of symmetry lower the factor: see A-2102 and A-2103.",
        ),
        sources=(gb50429("Appendix B and commentary to 7.2.2", "Tables B-1 and B-2 and the formula behind them."),),
        related=("mechanical/A-2102", "mechanical/A-2103"),
        formula=_formula,
    )
)
