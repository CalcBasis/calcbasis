"""mechanical/A-9110 — deflection of aluminium sheeting (EN 1999-1-4)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, PROOF, YOUNG, bad, choice, outside, passes, positive
from ._sheet_shell import SHEET_NOTE, en1999_4, mechanics

CALC_ID = "mechanical/A-9110"
MOMENT = {"one": 1.0 / 8.0, "two": 1.0 / 8.0, "three": 1.0 / 10.0}
SAG = {"one": 5.0 / 384.0, "two": 0.005416, "three": 0.006885}  # end span


def _formula(v, ctx):
    gross, effective = v["gross_inertia"], v["effective_inertia"] or v["gross_inertia"]
    if effective > gross * (1.0 + EPS):
        raise bad("The effective second moment of area is above the full one.", "Check the two values.")
    span, load_ = v["span"], v["line_load"]
    moment = MOMENT[v["spans"]] * load_ * span**2 / 1.0e6
    stress = moment * 1.0e6 / v["gross_modulus"]
    if stress > v["proof_strength"] * (1.0 + EPS):
        raise outside(CALC_ID, "the stress is above the proof strength.", "Use a stronger profile or a shorter span.")
    used = gross - stress / v["proof_strength"] * (gross - effective)
    sag = SAG[v["spans"]] * load_ * span**4 / (YOUNG * used)
    limit = span / v["limit_ratio"]
    out = {
        "moment": moment,
        "stress": stress,
        "working_inertia": used,
        "deflection": sag,
        "limit": limit,
        "utilization": sag / limit,
    }
    passes(ctx, out["utilization"], "The deflection")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of aluminium sheeting (EN 1999-1-4)",
        version="1.0.0",
        summary=(
            "Second moment of area of cold-formed aluminium sheeting at working load by Eurocode 9 part "
            "1-4, and the deflection over one to three equal spans."
        ),
        keywords=(
            "deflection aluminium trapezoidal sheeting",
            "effective second moment of area serviceability aluminum sheet",
            "Ieff,ser EN 1999-1-4 7.1",
            "欧标 铝压型板 挠度",
            "EN 1999-1-4 使用极限状态 有效惯性矩",
        ),
        inputs=(
            positive("line_load", "Working load on the width of sheeting considered.", "kN/m", "q_k"),
            positive("span", "Span between supports.", "mm", "l"),
            choice("spans", "Equal spans in a row, all loaded.", "one", "two", "three"),
            positive("gross_inertia", "Second moment of area of the full section, same width.", "mm**4", "I_gr"),
            positive(
                "effective_inertia",
                "Second moment of area of the effective section at full strength, if parts buckle.",
                "mm**4",
                "I_eff",
                required=False,
            ),
            positive(
                "gross_modulus", "Section modulus of the full section for the edge in compression.", "mm**3", "W_gr"
            ),
            PROOF,
            positive("limit_ratio", "Span over the largest deflection allowed.", "1", "l/δ_lim"),
        ),
        outputs=(
            Output("deflection", "Largest deflection.", "mm", "δ"),
            Output("limit", "Largest deflection allowed.", "mm", "δ_lim"),
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("working_inertia", "Second moment of area at working load.", "mm**4", "I_eff,ser"),
            Output("stress", "Largest stress in the full section.", "MPa", "σ_gr"),
            Output("moment", "Largest moment.", "kN*m", "M_k", intermediate=True),
        ),
        formulas=(
            "I_eff,ser = I_gr − σ_gr·(I_gr − I_eff)/f_o",
            "σ_gr = M_k/W_gr, M_k = q_k·l²/8; three spans: q_k·l²/10",
            "δ = k·q_k·l⁴/(E·I_eff,ser)",
            "k = 5/384 for one span, 0.00542 for two, 0.00688 for three",
        ),
        assumptions=(
            "The same second moment of area holds along the whole span.",
            "The code leaves the deflection limit to the project.",
        ),
        limitations=(
            SHEET_NOTE,
            "All spans are loaded. One loaded span of several sags more.",
            "Slip in overlaps is not included.",
        ),
        sources=(
            en1999_4("7.1 and 7.3", "Serviceability of sheeting."),
            mechanics(
                "Deflection of continuous beams with equal spans",
                "Largest deflection of beams with one to three equal spans under even load.",
            ),
        ),
        related=(
            "mechanical/A-9101",
            "mechanical/A-9102",
            "mechanical/A-9002",
        ),
        formula=_formula,
    )
)
