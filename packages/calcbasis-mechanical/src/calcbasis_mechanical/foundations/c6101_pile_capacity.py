"""mechanical/C-6101 — Axial capacity of a single pile from soil resistances (JGJ 94, GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, gb55003, jgj94, not_negative, positive
from ._piles import SAFETY, SCOPE, SOIL_VALUES, TESTS, layers, side_sum, solid

CALC_ID = "mechanical/C-6101"


def _formula(v, ctx):
    perimeter, area = solid(v["shape"], v["pile_size"])
    side = perimeter * side_sum(v["layers"])
    tip = v["tip_resistance"] * area
    total = side + tip
    if total <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: all resistances are zero.", hint="Give a side resistance or a tip resistance."
        )
    result = {}
    if v["basis"] == "ultimate":
        capacity = total / v["safety_factor"]
        result["ultimate_capacity"] = total
    else:
        capacity = total
    if v.get("load") is not None:
        use = 100.0 * v["load"] / capacity
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the characteristic capacity.")
    length = sum(r["thickness"] for r in v["layers"])
    return {
        "capacity": capacity,
        **result,
        "side_part": side,
        "tip_part": tip,
        "tip_share": 100.0 * tip / total,
        "length": length,
        "perimeter": perimeter,
        "tip_area": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Axial capacity of a single pile from soil resistances (JGJ 94, GB 50007)",
        version="1.0.0",
        summary="Ultimate and characteristic capacity of a round or square pile from the side resistance of each soil layer and the tip resistance, to JGJ 94-2008, 5.3.5, or GB 50007-2011, 8.5.6.",
        keywords=(
            "pile capacity",
            "一根桩",
            "承受荷载",
            "skin friction",
            "end bearing",
            "side resistance",
            "tip resistance",
            "single pile",
            "单桩竖向承载力",
            "极限侧阻力",
            "极限端阻力",
            "经验参数法",
            "承载力特征值",
            "JGJ 94",
            "GB 50007",
        ),
        inputs=(
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most bored piles are round",
            ),
            positive("pile_size", "Diameter of a round pile or side of a square pile.", "m", "d"),
            layers(
                "Side resistance of this layer, ultimate or characteristic as chosen in basis. Zero for fill that still settles."
            ),
            not_negative(
                "tip_resistance", "Tip resistance, ultimate or characteristic as chosen in basis.", "kPa", "q_p"
            ),
            Param(
                "basis",
                "Kind of the resistances: ultimate values (q_sik, q_pk of JGJ 94) or characteristic values (q_sia, q_pa of GB 50007).",
                kind="choice",
                choices=("ultimate", "characteristic"),
                default="ultimate",
                default_reason="soil reports for piles mostly follow JGJ 94",
            ),
            SAFETY,
            positive("load", "Characteristic load on the pile, for a check.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity.", "kN", "R_a"),
            Output("ultimate_capacity", "Ultimate capacity, when the resistances are ultimate values.", "kN", "Q_uk"),
            Output("utilization", "Load over the characteristic capacity.", "percent", "η"),
            Output("side_part", "Part of the shaft.", "kN", "Q_s"),
            Output("tip_part", "Part of the tip.", "kN", "Q_p"),
            Output("tip_share", "Part of the tip in the whole capacity.", "percent", "α_p"),
            Output("length", "Length of the pile in the soil.", "m", "l"),
            Output("perimeter", "Perimeter of the shaft.", "m", "u"),
            Output("tip_area", "Area of the tip.", "m**2", "A_p"),
        ),
        formulas=(
            "Q_s = u·Σ q_si·l_i, Q_p = q_p·A_p",
            "ultimate values: Q_uk = Q_s + Q_p, R_a = Q_uk/K",
            "characteristic values: R_a = Q_s + Q_p",
            "round: u = π·d, A_p = π·d²/4; square: u = 4·d, A_p = d²",
            "α_p = Q_p/(Q_s + Q_p), l = Σ l_i",
        ),
        assumptions=("The pile is solid and has the same section from head to tip.",),
        limitations=(
            SCOPE,
            SOIL_VALUES,
            TESTS,
            "Bored piles of 0.8 m and more need the size factors of C-6103. Open pipe piles need C-6104 or C-6111, piles in rock C-6105.",
            "Soil that settles more than the pile hangs on it and loads it. This is not included.",
        ),
        sources=(
            jgj94("5.3.5, 5.2.2", "Side and tip resistance; safety factor of 2."),
            gb55003("5.2.4, 5.2.5", "Characteristic capacity from the ultimate one; load tests."),
            gb50007("8.5.6", "Estimate with characteristic values."),
        ),
        related=(
            "mechanical/C-6002",
            "mechanical/C-6103",
            "mechanical/C-6104",
            "mechanical/C-6105",
        ),
        formula=_formula,
    )
)
