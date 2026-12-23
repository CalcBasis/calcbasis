"""mechanical/A-8001 — proof strength of hot aluminium alloys (EN 1999-1-2)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999_fire import (
    ALLOY,
    EN_FIRE_NOTE,
    GAMMA_FIRE,
    TWO_HOURS,
    en1999_fire,
    positive,
    proof_ratio,
    temperature,
)

CALC_ID = "mechanical/A-8001"


def _formula(v, ctx):
    ratio = proof_ratio(v["alloy"], v["temperature"])
    if v["alloy"] == "other":
        ctx.warn("lower_limit", "Lower limit for alloys without their own values. Tests may show a higher strength.")
    hot = ratio * v["proof_strength"]
    return {"hot_strength": hot, "strength_factor": ratio, "design_strength": hot / v["gamma_m_fi"]}


register(
    Calculation(
        id=CALC_ID,
        name="Strength of aluminium alloys in fire (EN 1999-1-2)",
        version="1.0.0",
        summary=(
            "0.2 % proof strength of a hot aluminium alloy and its share of the strength at room temperature, for 25 "
            "alloys and tempers and a lower limit for all others, by Eurocode 9 part 1-2."
        ),
        keywords=(
            "aluminium strength at high temperature",
            "aluminum strength reduction factor fire",
            "6082-T6 proof strength 200 degrees",
            "铝合金 高温强度 折减系数",
            "EN 1999-1-2 高温 屈服强度",
        ),
        inputs=(
            ALLOY,
            temperature("temperature", "Temperature of the metal."),
            positive("proof_strength", "0.2 % proof strength at room temperature.", "MPa", "f_o"),
            GAMMA_FIRE,
        ),
        outputs=(
            Output("hot_strength", "0.2 % proof strength at the temperature.", "MPa", "f_o,θ"),
            Output("strength_factor", "Share of the strength at room temperature.", "1", "k_o"),
            Output("design_strength", "Design strength in fire.", "MPa", "f_fi,d"),
        ),
        formulas=(
            "k_o from tables 1a, 1b and A.1 at 20, 100, 150, 200, 250, 300, 350 and 550 °C, linear in between",
            "f_o,θ = k_o·f_o, f_fi,d = f_o,θ/γ_M,fi",
        ),
        assumptions=(
            TWO_HOURS,
            "6082-T4 can gain strength by ageing in the heat. That gain is not counted.",
        ),
        limitations=(
            EN_FIRE_NOTE,
            "In a heat-affected zone, start from the strength of the soft metal at room temperature.",
            "The strength after the fire, when the metal is cold again, is not covered.",
        ),
        sources=(en1999_fire("3.2.1, tables 1a, 1b and A.1; 2.3", "Proof strength ratios for up to two hours."),),
        related=("mechanical/A-8002", "mechanical/A-8202", "mechanical/G-8405"),
        formula=_formula,
    )
)
