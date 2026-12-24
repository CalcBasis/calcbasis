"""mechanical/H-1302 — whether fins are worth it."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import (
    AHTT_FIN,
    SECTION_FORMULA,
    SECTION_PARAMS,
    check_thin,
    coefficient,
    fin_parameter,
    fin_section,
    fraction,
    positive,
    scope_error,
)

CALC_ID = "mechanical/H-1302"


def _formula(v, ctx):
    area, perimeter = fin_section(CALC_ID, v)
    h, k, length = v["coefficient"], v["conductivity"], v["length"] / 1000.0
    if not 0.0 < v["limit_share"] < 1.0:
        raise scope_error(CALC_ID, "the share must lie between 0 and 1.", "The limit itself needs an endless fin.")
    m = fin_parameter(h, perimeter, k, area)
    n, beta = m * length, h / (m * k)
    limit = math.sqrt(k * perimeter / (h * area))
    share = (beta + math.tanh(n)) / (1.0 + beta * math.tanh(n))
    out = {
        "effectiveness": limit * share,
        "largest_effectiveness": limit,
        "reached_share": share,
        "useful_length": 1000.0 * math.atanh(v["limit_share"]) / m,
        "efficiency": limit * share * area / (perimeter * length + area),
        "fin_number": n,
        "biot": check_thin(ctx, h, area, perimeter, k),
    }
    if v["target_effectiveness"] is not None:
        out["smallest_conductivity"] = v["target_effectiveness"] ** 2 * h * area / perimeter
    if out["effectiveness"] <= 1.0:
        ctx.warn("no_gain", "The fin gives off no more heat than the bare wall: it insulates.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fin effectiveness: does a fin pay, and how long should it be",
        version="1.0.0",
        summary=(
            "How many times more heat a fin gives off than the wall it stands on, the limit no length can exceed, "
            "the length that reaches a chosen share of it, and the conductivity needed for a target."
        ),
        keywords=(
            "fin effectiveness",
            "is a fin worth it",
            "fin length limit",
            "fin conductivity required",
            "extended surface justification",
            "肋片有效度",
            "是否值得加肋",
            "肋片长度极限",
            "加肋判断",
        ),
        inputs=(
            *SECTION_PARAMS,
            positive("length", "Length from the root to the tip.", "mm", "L"),
            positive("conductivity", "Thermal conductivity of the fin.", "W/(m*K)", "k"),
            coefficient("coefficient", "Surface coefficient along the fin, with radiation.", "h"),
            fraction(
                "limit_share",
                "Share of the greatest heat flow that a good length should reach.",
                "s",
                required=False,
                default=0.95,
                default_reason="the last few percent cost much material",
            ),
            positive(
                "target_effectiveness",
                "Effectiveness wanted, for the smallest conductivity.",
                "1",
                "ε_t",
                required=False,
            ),
        ),
        outputs=(
            Output("effectiveness", "Heat flow of the fin over that of the bare root area.", "1", "ε_f"),
            Output("largest_effectiveness", "Limit for a very long fin.", "1", "ε_m"),
            Output("reached_share", "Share of the limit that this length reaches.", "1", "s_f"),
            Output("useful_length", "Length with an insulated tip that reaches the chosen share.", "mm", "L_u"),
            Output("efficiency", "Efficiency of the fin, tip included.", "1", "η_f"),
            Output("smallest_conductivity", "Conductivity a very long fin needs for the target.", "W/(m*K)", "k_t"),
            Output("fin_number", "m times the length.", "1", "N_L"),
            Output("biot", "Biot number across the section.", "1", "Bi"),
        ),
        formulas=(
            SECTION_FORMULA,
            "m = √(h·P/(k·A_c)), N_L = m·L, β = h/(m·k)",
            "ε_m = √(k·P/(h·A_c))",
            "ε_f = ε_m·(β + tanh N_L)/(1 + β·tanh N_L), s_f = ε_f/ε_m",
            "L_u = artanh(s)/m",
            "η_f = ε_f·A_c/(P·L + A_c), k_t = ε_t²·h·A_c/P, Bi = h·A_c/(P·k)",
        ),
        assumptions=(
            "The tip gives off heat with the same coefficient as the sides.",
            "The coefficient on the bare wall would be the same as on the fin.",
        ),
        limitations=(
            (
                "Fins help on the side with the poor coefficient, gases above all. Whether they pay depends on cost, "
                "weight and pressure drop too."
            ),
        ),
        sources=(AHTT_FIN,),
        related=(
            "mechanical/H-1301",
            "mechanical/H-1303",
            "mechanical/V-9402",
        ),
        formula=_formula,
    )
)
