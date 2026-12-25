"""mechanical/A-8204 — aluminium columns in fire (EN 1999-1-2)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import GAMMA_1
from ._en1999_fire import (
    ALLOY,
    COOL_ENOUGH,
    EN_FIRE_NOTE,
    GAMMA_FIRE,
    HOTTEST,
    TWO_HOURS,
    choice,
    en1999_fire,
    load,
    passes,
    positive,
    proof_ratio,
)

CALC_ID = "mechanical/A-8204"
CREEP = 1.2
STOREY = {"intermediate": 0.5, "top": 0.7}


def _formula(v, ctx):
    factor = proof_ratio(v["alloy"], v["temperature"])
    resistance = factor * v["buckling_resistance"] * v["gamma_m1"] / (CREEP * v["gamma_m_fi"])
    out = {"strength_factor": factor, "resistance": resistance}
    if v["storey_height"] is not None and v["storey"] != "none":
        out["buckling_length"] = STOREY[v["storey"]] * v["storey_height"]
    if resistance <= 0.0:
        ctx.warn("no_strength", "The metal has no strength left at this temperature.")
    elif v["force"] is not None:
        out["utilization"] = v["force"] / resistance
        passes(ctx, out["utilization"], "The column")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium columns in fire (EN 1999-1-2)",
        version="1.0.0",
        summary=(
            "Buckling resistance of a hot aluminium column by Eurocode 9 part 1-2, with the factor for creep and the "
            "shorter buckling length of columns that pass through several storeys."
        ),
        keywords=(
            "aluminium column fire resistance",
            "aluminum strut buckling in fire creep factor 1.2",
            "Nb,fi,Rd aluminium",
            "铝合金柱 火灾 屈曲承载力",
            "EN 1999-1-2 受压 耐火 蠕变",
        ),
        inputs=(
            ALLOY,
            HOTTEST,
            positive("buckling_resistance", "Cold buckling resistance (A-2203).", "kN", "N_b,Rd"),
            load("force", "Design compression force in the fire.", "kN", "N_fi,Ed", required=False),
            choice(
                "storey",
                "Column in a braced frame where each storey is its own fire compartment: intermediate or top storey.",
                "none",
                "intermediate",
                "top",
                default="none",
                default_reason="Same buckling length as without fire.",
            ),
            positive("storey_height", "System length of the column in the storey.", "m", "L", required=False),
            GAMMA_1,
            GAMMA_FIRE,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Buckling resistance in fire.", "kN", "N_b,fi,Rd"),
            Output("strength_factor", "Share of the cold strength.", "1", "k_o"),
            Output(
                "buckling_length", "Buckling length you may use for the cold resistance in this check.", "m", "l_fi"
            ),
        ),
        formulas=(
            "N_b,fi,Rd = k_o·N_b,Rd·γ_M1/(1.2·γ_M,fi)",
            "k_o = strength factor of A-8001 at θ_al",
            "l_fi = 0.5·L for an intermediate storey, 0.7·L for the top storey",
            "U = N_fi,Ed/N_b,fi,Rd",
        ),
        assumptions=(
            COOL_ENOUGH,
            TWO_HOURS,
            "The factor 1.2 covers creep of the hot metal.",
            "Strength and stiffness are taken to fall by the same share.",
        ),
        limitations=(
            EN_FIRE_NOTE,
            "The shorter buckling length needs a column that runs through above and below, and floors that last at "
            "least as long as the column. It is only shown here: use it in A-2203 to get the cold resistance.",
            "Compression with bending: use the rules for room temperature with the loads and resistances in fire.",
        ),
        sources=(en1999_fire("4.2.2.4, equation (4.9) and figure 6", "Columns in fire."),),
        related=("mechanical/A-2203", "mechanical/A-8001", "mechanical/A-8203"),
        formula=_formula,
    )
)
