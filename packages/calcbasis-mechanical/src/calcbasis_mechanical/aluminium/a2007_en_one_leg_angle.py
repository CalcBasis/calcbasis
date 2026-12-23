"""mechanical/A-2007 — aluminium angles bolted through one leg (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import (
    EN_NOTE,
    EPS,
    GAMMA_1,
    GAMMA_2,
    PROOF,
    ULTIMATE,
    between,
    check_strengths,
    en1999,
    load,
    need,
    outside,
    passes,
    positive,
)

CALC_ID = "mechanical/A-2007"


def _formula(v, ctx):
    check_strengths(v)
    bolts, strength = v["bolts"], v["ultimate_strength"] / v["gamma_m2"] / 1.0e3
    out = {}
    if bolts == 1.0:
        resistance = 2.0 * need(v, "outer_area", "A joint with one bolt") * strength
    else:
        ratio = need(v, "pitch", "A joint with more bolts") / v["hole_diameter"]
        if ratio < 2.2 * (1.0 - EPS):
            raise outside(CALC_ID, "the bolts are closer than 2.2·d_0.", "Move the bolts apart (A-6103).")
        low = 0.4 if bolts == 2.0 else 0.5
        factor = low + (0.7 - low) * between((ratio - 2.5) / 2.5, 0.0, 1.0)
        resistance = factor * need(v, "net_area", "A joint with more bolts") * strength
        out["reduction_factor"] = factor
    if v["gross_area"] is not None:
        out["yield_resistance"] = v["gross_area"] * v["proof_strength"] / v["gamma_m1"] / 1.0e3
    lowest = min(resistance, out.get("yield_resistance", resistance))
    use = v["force"] / lowest
    passes(ctx, use, "The angle")
    return {"utilization": use, "resistance": lowest, "net_resistance": resistance, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium angles bolted through one leg (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Tension resistance of an aluminium angle that is held by one row of bolts in one leg, by "
            "Eurocode 9. The off-centre force is covered by a factor."
        ),
        keywords=(
            "single angle bolted one leg aluminium tension",
            "angle one row of bolts aluminum Eurocode 9",
            "beta2 beta3 angle connection EN 1999 8.5.2.3",
            "铝合金角铝 单边连接 受拉",
            "欧标 角铝 一肢 螺栓连接",
        ),
        inputs=(
            load("force", "Design tension force.", "kN", "N_Ed"),
            positive("bolts", "Bolts in the row; 3 stands for 3 or more.", "1", "n", whole=True),
            positive("hole_diameter", "Hole diameter.", "mm", "d_0"),
            positive(
                "pitch", "Spacing of the bolts along the angle, for 2 or more bolts.", "mm", "p_1", required=False
            ),
            positive(
                "outer_area",
                "One bolt: area of the leg between the hole and its free edge, with the bulb.",
                "mm**2",
                "A_1",
                required=False,
            ),
            positive(
                "net_area",
                (
                    "More bolts: net area of the angle. If the shorter leg is bolted, that of an angle with two "
                    "such legs."
                ),
                "mm**2",
                "A_net",
                required=False,
            ),
            positive("gross_area", "Gross area, to check yielding too.", "mm**2", "A_g", required=False),
            PROOF,
            ULTIMATE,
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("utilization", "Force over resistance.", "1", "U"),
            Output("resistance", "Lowest resistance.", "kN", "N_Rd"),
            Output("net_resistance", "Resistance of the net section.", "kN", "N_u,Rd"),
            Output("reduction_factor", "Factor for the off-centre force.", "1", "β"),
            Output("yield_resistance", "Resistance of the gross section to yielding.", "kN", "N_o,Rd"),
        ),
        formulas=(
            "n = 1: N_u,Rd = 2·A_1·f_u/γ_M2",
            "n ≥ 2: N_u,Rd = β·A_net·f_u/γ_M2",
            "n = 2: β = 0.4 at p_1 = 2.5·d_0 to 0.7 at 5·d_0",
            "n ≥ 3: β = 0.5 at p_1 = 2.5·d_0 to 0.7 at 5·d_0",
            "N_o,Rd = A_g·f_o/γ_M1, U = N_Ed/min(N_u,Rd; N_o,Rd)",
        ),
        assumptions=("The bolts stand in one row along the leg.",),
        limitations=(
            EN_NOTE,
            "Also check the bolts (A-6101) and block tearing (A-6106).",
            "Angles that are welded, or bolted through both legs, are not covered.",
        ),
        sources=(en1999("8.5.2.3 and table 8.3", "Angles connected by one leg."),),
        related=(
            "mechanical/A-2002",
            "mechanical/A-2006",
            "mechanical/A-6101",
        ),
        formula=_formula,
    )
)
