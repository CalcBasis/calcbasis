"""mechanical/X-1210 — consistency of equilibrium data."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-1210"


AREA = own(
    "Integral of the equation of Gibbs and Duhem",
    "At constant temperature and nearly constant pressure the integral of ln(γ_1/γ_2) over x from 0 to 1 is zero.",
)


def _formula(v, ctx):
    rows = sorted(v["points"], key=lambda row: row["x"])
    xs = [row["x"] for row in rows]
    if any(right - left < 1e-6 for left, right in zip(xs, xs[1:], strict=False)):
        raise value_error(CALC_ID, "two points have the same liquid.", "Give their mean.")
    gs = [
        math.log(row["y"] / (1.0 - row["y"]) * (1.0 - row["x"]) / row["x"])
        + math.log(row["vapor_pressure_2"] / row["vapor_pressure_1"])
        for row in rows
    ]
    start = gs[0] - xs[0] * (gs[1] - gs[0]) / (xs[1] - xs[0])
    end = gs[-1] + (1.0 - xs[-1]) * (gs[-1] - gs[-2]) / (xs[-1] - xs[-2])
    xs, gs = [0.0, *xs, 1.0], [start, *gs, end]
    above = below = 0.0
    for left, right, a, b in zip(xs, xs[1:], gs, gs[1:], strict=False):
        wide = right - left
        if a * b < 0.0:
            cut = wide * a / (a - b)
            areas = 0.5 * a * cut, 0.5 * b * (wide - cut)
        else:
            areas = (0.5 * (a + b) * wide,)
        above += sum(max(x, 0.0) for x in areas)
        below -= sum(min(x, 0.0) for x in areas)
    if above + below < 1e-9:
        raise scope_error(CALC_ID, "the mixture is ideal, there is no area.", "Nothing to test.")
    part = 100.0 * abs(above - below) / (above + below)
    if part > v["limit"]:
        ctx.warn("not_consistent", "The areas differ more than accepted: do not fit constants to these data unchecked.")
    if rows[0]["x"] > 0.15 or rows[-1]["x"] < 0.85:
        ctx.warn("ends", "The data do not reach near both pure components: the ends are drawn on.")
    return {
        "positive_area": above,
        "negative_area": below,
        "net_area": above - below,
        "difference": part,
        "start_value": start,
        "end_value": end,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Consistency of binary vapour-liquid data: area test",
        version="1.0.0",
        summary=(
            "Checks measured equilibrium data of two components with the area under the logarithm of the ratio of "
            "the activity coefficients, which must cancel out over the whole range."
        ),
        keywords=(
            "thermodynamic consistency test",
            "area test vapor liquid equilibrium",
            "Redlich-Kister test",
            "Gibbs-Duhem check",
            "VLE data quality",
            "热力学一致性检验",
            "面积检验法",
            "汽液平衡数据 检验",
            "Gibbs-Duhem 检验",
        ),
        inputs=(
            Param(
                "points",
                "Measured points, in any order.",
                kind="table",
                min_rows=4,
                max_rows=60,
                fields=(
                    inner_fraction("x", "Mole fraction of component 1 in the liquid.", "x_i"),
                    inner_fraction("y", "Mole fraction of component 1 in the vapour.", "y_i"),
                    positive(
                        "vapor_pressure_1",
                        "Vapour pressure of component 1 at the temperature of the point.",
                        "kPa",
                        "p_1i",
                    ),
                    positive(
                        "vapor_pressure_2",
                        "Vapour pressure of component 2 at the temperature of the point.",
                        "kPa",
                        "p_2i",
                    ),
                ),
            ),
            positive(
                "limit",
                "Largest difference of the areas that is accepted.",
                "%",
                "D_m",
                default=10.0,
                default_reason="a value to start with",
            ),
        ),
        outputs=(
            Output("positive_area", "Area above zero.", "1", "A_p"),
            Output("negative_area", "Area below zero.", "1", "A_n"),
            Output("net_area", "Difference of both.", "1", "A_d"),
            Output("difference", "Difference over the sum of the areas.", "%", "D_A"),
            Output("start_value", "Logarithm of the ratio, drawn on to pure component 2.", "1", "g_0"),
            Output("end_value", "Logarithm of the ratio, drawn on to pure component 1.", "1", "g_1"),
        ),
        formulas=(
            "g_i = ln(γ_1/γ_2) = ln[y_i·(1 − x_i)·p_2i/((1 − y_i)·x_i·p_1i)]",
            "g is straight between the points, and drawn on to x = 0 and x = 1",
            "A_p: area under g where g > 0, A_n: where g < 0",
            "A_d = A_p − A_n = ∫ g dx",
            "D_A = 100·|A_d|/(A_p + A_n)",
            "consistent when D_A ≤ D_m",
        ),
        assumptions=(
            "Ideal vapour; the vapour pressures are those of each point.",
            "For data at constant pressure the heat of mixing is left out, which adds an area of its own.",
        ),
        limitations=(
            "The total pressure cancels out, so this test says nothing about a wrong pressure.",
            "Data without points near both ends depend on the lines drawn on.",
            ("A small area on both sides, as in nearly ideal mixtures, makes the percentage large without any fault."),
        ),
        sources=(AREA,),
        related=(
            "mechanical/X-1203",
            "mechanical/X-1207",
            "mechanical/X-1208",
            "mechanical/X-1213",
        ),
        formula=_formula,
    )
)
