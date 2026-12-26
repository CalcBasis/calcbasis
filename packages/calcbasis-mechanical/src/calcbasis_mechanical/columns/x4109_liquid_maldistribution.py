"""mechanical/X-4109 — loss of efficiency by bad liquid distribution."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive

CALC_ID = "mechanical/X-4109"


PARALLEL = own(
    "Two absorbers side by side with uneven liquid",
    "Outlet of each part from the balance and rate equation of a counterflow absorber, mixed by area.",
)


def _rest(s, n):
    """Part of the solute left in the gas."""
    if abs(s - 1.0) < 1e-7:
        return 1.0 / (1.0 + n)
    if n * (1.0 - s) > 700.0:
        return 0.0
    return (1.0 - s) / (math.exp(n * (1.0 - s)) - s)


def _formula(v, ctx):
    n, s, a, poor = v["transfer_units"], v["stripping_factor"], v["poor_area"], v["poor_liquid"]
    rich = (1.0 - a * poor) / (1.0 - a)
    first, second = _rest(s / poor, n), _rest(s / rich, n)
    mixed = a * first + (1.0 - a) * second
    units = 1.0 / mixed - 1.0 if abs(s - 1.0) < 1e-7 else math.log((1.0 - s) / mixed + s) / (1.0 - s)
    if units < 0.7 * n:
        ctx.warn("distribution", "More than 30 % of the packing is lost: improve the distributor or split the bed.")
    return {
        "even_rest": _rest(s, n),
        "uneven_rest": mixed,
        "poor_rest": first,
        "rich_rest": second,
        "rich_liquid": rich,
        "effective_units": units,
        "efficiency": units / n,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Packed column: loss of efficiency by uneven liquid",
        version="1.0.0",
        summary=(
            "Effect of a part of the cross section that gets too little liquid on the gas leaving an absorber, "
            "and the height of packing that is lost by it."
        ),
        keywords=(
            "liquid maldistribution packed column",
            "uneven liquid distribution efficiency",
            "parallel column model",
            "packing efficiency loss distributor",
            "液体分布不均 填料塔",
            "填料效率 下降",
            "壁流 沟流 影响",
            "分布不均 效率",
        ),
        inputs=(
            positive(
                "transfer_units", "Gas side transfer units of the packing when all is even.", "1", "N", hard_max=100.0
            ),
            positive(
                "stripping_factor",
                "Slope of the equilibrium line times gas over liquid flow, for the whole column.",
                "1",
                "S",
                hard_max=100.0,
            ),
            inner_fraction("poor_area", "Part of the cross section that gets too little liquid.", "a"),
            Param("poor_liquid", "Liquid per area there over the mean.", symbol="r_1", hard_min=0.01, hard_max=1.0),
        ),
        outputs=(
            Output("even_rest", "Part of the solute left in the gas when all is even.", "1", "φ_0"),
            Output("uneven_rest", "Part left with uneven liquid.", "1", "φ"),
            Output("poor_rest", "Part left in the gas from the poor area.", "1", "φ_1"),
            Output("rich_rest", "Part left in the gas from the other area.", "1", "φ_2"),
            Output("rich_liquid", "Liquid per area in the other area over the mean.", "1", "r_2"),
            Output("effective_units", "Transfer units that an even column with this result would have.", "1", "N_e"),
            Output("efficiency", "Effective over real transfer units.", "1", "η_N"),
        ),
        formulas=(
            "r_2 = (1 − a·r_1)/(1 − a)",
            "f(S, N) = (1 − S)/{exp[N·(1 − S)] − S}, f(1, N) = 1/(1 + N)",
            "φ_0 = f(S, N), φ_1 = f(S/r_1, N), φ_2 = f(S/r_2, N)",
            "φ = a·φ_1 + (1 − a)·φ_2",
            "N_e = ln[(1 − S)/φ + S]/(1 − S), for S = 1: 1/φ − 1",
            "η_N = N_e/N",
        ),
        assumptions=(
            "Two columns side by side with the same gas per area and no exchange between them.",
            (
                "Straight equilibrium line, fresh liquid without solute, the same height of a transfer unit in both "
                "parts."
            ),
        ),
        limitations=(
            "Packing spreads the liquid sideways, so a tall narrow bed suffers less than this.",
            "A poor area also wets worse, which this model leaves out.",
            "The more transfer units a bed has the more it suffers: split it and distribute again.",
        ),
        sources=(PARALLEL,),
        related=(
            "mechanical/S-4107",
            "mechanical/S-4109",
            "mechanical/X-4011",
            "mechanical/X-5110",
        ),
        formula=_formula,
    )
)
