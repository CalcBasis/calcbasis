"""mechanical/A-2206 — buckling length of members (EN 1999-1-1)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, PROOF, YOUNG, choice, en1999, optional, positive

CALC_ID = "mechanical/A-2206"
FACTORS = {
    "fixed_fixed": 0.7,
    "fixed_pinned": 0.85,
    "pinned_pinned": 1.0,
    "sway_fixed": 1.25,
    "sway_partial": 1.5,
    "cantilever": 2.1,
}  # table 6.8


def _formula(v, ctx):
    factor = FACTORS[v["ends"]]
    effective = factor * v["length"]
    out = {"length_factor": factor, "buckling_length": effective}
    if v["radius"] is not None:
        slender = effective / v["radius"]
        out["slenderness"] = slender
        if v["proof_strength"] is not None:
            out["relative_slenderness"] = slender / pi * sqrt(v["area_ratio"] * v["proof_strength"] / YOUNG)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling length of aluminium struts and columns (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Buckling length factor for six end conditions by table 6.8 of Eurocode 9, with the buckling "
            "length and slenderness."
        ),
        keywords=(
            "buckling length factor k aluminium Eurocode 9",
            "effective length aluminum column end conditions",
            "EN 1999 table 6.8 k factor",
            "铝合金 计算长度系数 欧标",
            "欧标铝合金柱 端部约束 计算长度",
        ),
        inputs=(
            choice(
                "ends",
                (
                    "Ends of the member. fixed_fixed: held and restrained in direction at both ends; fixed_pinned: "
                    "direction restrained at one end; pinned_pinned: free to rotate; sway_fixed: held at one end, "
                    "both ends restrained in direction; sway_partial: one end fixed, the other not held and only "
                    "partly restrained in direction; cantilever: one end fixed, the other free."
                ),
                "fixed_fixed",
                "fixed_pinned",
                "pinned_pinned",
                "sway_fixed",
                "sway_partial",
                "cantilever",
            ),
            positive("length", "Length between points of lateral support; for a cantilever its length.", "mm", "L"),
            positive(
                "radius",
                "Radius of gyration of the gross section about the axis of buckling.",
                "mm",
                "i",
                required=False,
            ),
            optional(PROOF),
            positive(
                "area_ratio",
                "Effective over gross area; below 1 for class 4 sections (A-2201).",
                "1",
                "A_eff/A",
                hard_max=1.0,
                default=1.0,
                default_reason="Sections of class 1 to 3.",
            ),
        ),
        outputs=(
            Output("length_factor", "Buckling length factor.", "1", "k"),
            Output("buckling_length", "Buckling length.", "mm", "L_cr"),
            Output("slenderness", "Buckling length over radius of gyration.", "1", "λ"),
            Output("relative_slenderness", "Relative slenderness for the column curve (A-2202).", "1", "λ_rel"),
        ),
        formulas=(
            "k = 0.7 (fixed_fixed), 0.85 (fixed_pinned), 1.0 (pinned_pinned)",
            "k = 1.25 (sway_fixed), 1.5 (sway_partial), 2.1 (cantilever)",
            "L_cr = k·L, λ = L_cr/i",
            "λ_rel = λ/π·√(A_eff/A·f_o/E)",
        ),
        assumptions=(
            "The factors for fixed ends are larger than in theory, because real joints deform.",
            "The member has the same section and the same force over its length.",
        ),
        limitations=(
            EN_NOTE,
            ("Members of frames that can sway need the stiffness of the beams (A-4402) or a second-order analysis."),
            "Twisting of open sections is a separate check (A-2204, A-2207).",
        ),
        sources=(en1999("6.3.1.3(2) and table 6.8", "Buckling length factors."),),
        related=(
            "mechanical/A-2202",
            "mechanical/A-2203",
            "mechanical/A-2402",
        ),
        formula=_formula,
    )
)
