"""mechanical/A-9209 — tolerance classes of aluminium shells (EN 1999-1-5)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import CLASS, EPS, GAMMA_1, PROOF, choice, load, positive
from ._sheet_shell import SHELL_NOTE, en1999_5, imperfection

CALC_ID = "mechanical/A-9209"


def _formula(v, ctx):
    load_, proof = v["direction"], v["proof_strength"]
    basis = proof / sqrt(3.0) if load_ == "shear" else proof
    slender = sqrt(basis / v["critical_stress"])
    out, lowest = {"slenderness": slender}, None
    for tolerance in "1234":
        dent, chi = imperfection(load_, v["buckling_class"], tolerance, slender, proof, v["clamped"] == "yes")
        strength = dent * chi * basis / v["gamma_m1"]
        out["factor_" + tolerance], out["resistance_" + tolerance] = dent, strength
        if lowest is None and v["stress"] <= strength * (1.0 + EPS):
            lowest = float(tolerance)
    out["buckling_factor"] = chi
    if lowest is None:
        ctx.warn("limit_exceeded", "No tolerance class is enough for this stress. Use a thicker wall or closer rings.")
    else:
        out["needed_class"] = lowest
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tolerance class of aluminium shells (EN 1999-1-5)",
        version="1.0.0",
        summary=(
            "Compares the buckling resistance of an aluminium cylinder in tolerance classes 1 to 4 and "
            "finds the class of workmanship a given stress needs, by Eurocode 9 part 1-5."
        ),
        keywords=(
            "shell fabrication tolerance class aluminium",
            "imperfection factor alpha aluminum shell",
            "EN 1090-3 tolerance class EN 1999-1-5",
            "欧标 铝壳体 制造偏差等级",
            "铝壳体 缺陷系数 α",
        ),
        inputs=(
            choice(
                "direction",
                "Stress that causes buckling: along the axis, around the cylinder, or shear.",
                "axial",
                "hoop",
                "shear",
            ),
            positive("critical_stress", "Elastic critical stress in this direction (A-9201 to A-9203).", "MPa", "σ_cr"),
            PROOF,
            GAMMA_1,
            CLASS,
            choice(
                "clamped",
                "yes if the ends are held against turning; for class 4 under axial stress.",
                "no",
                "yes",
                default="no",
                default_reason="Safe value.",
            ),
            load(
                "stress",
                "Design stress in this direction.",
                "MPa",
                "σ_Ed",
                default=0.0,
                default_reason="Comparison only.",
            ),
        ),
        outputs=(
            Output("needed_class", "Lowest tolerance class that is enough.", "1", "c_min"),
            Output("resistance_1", "Design resistance in class 1.", "MPa", "σ_Rd1"),
            Output("resistance_2", "Design resistance in class 2.", "MPa", "σ_Rd2"),
            Output("resistance_3", "Design resistance in class 3.", "MPa", "σ_Rd3"),
            Output("resistance_4", "Design resistance in class 4.", "MPa", "σ_Rd4"),
            Output("factor_1", "Factor for dents in class 1.", "1", "α_1"),
            Output("factor_2", "Factor for dents in class 2.", "1", "α_2"),
            Output("factor_3", "Factor for dents in class 3.", "1", "α_3"),
            Output("factor_4", "Factor for dents in class 4.", "1", "α_4"),
            Output("buckling_factor", "Buckling factor of the perfect shell.", "1", "χ"),
            Output("slenderness", "Slenderness of the shell.", "1", "λ", intermediate=True),
        ),
        formulas=(
            "σ_Rd = α·χ·f_o/γ_M1, with f_o/√3 for shear",
            "λ = √(f_o/σ_cr)",
            "axial: α = 1/(1 + 2.60·((1/Q)·√(0.6·E/f_o)·(λ − λ_0))^1.44), Q = 16, 25, 40, 50 or 60",
            "hoop, shear: α = 1/(1 + 0.2·(1 − α_ref)·(λ − λ_0)/α_ref²), α_ref = 0.50 to 0.75",
            "χ = 1/(φ + √(φ² − λ²)) ≤ 1, φ = 0.5·(1 + μ·(λ − λ_0) + λ²)",
            "c_min = lowest class with σ_Rd ≥ σ_Ed",
        ),
        assumptions=("No welds across the stress and no internal pressure.",),
        limitations=(
            SHELL_NOTE,
            ("The limits for dents, misfit and roundness of each class stand in EN 1090-3 and are not repeated here."),
            "A higher class costs more in production and has to be written in the drawings.",
        ),
        sources=(
            en1999_5(
                "6.2 and annex A, tables A.3, A.4, A.7, A.8, A.10 and A.11",
                "Factors for imperfections by tolerance class.",
            ),
        ),
        related=(
            "mechanical/A-9201",
            "mechanical/A-9202",
            "mechanical/A-9203",
        ),
        formula=_formula,
    )
)
