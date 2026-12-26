"""mechanical/U-2101 — order of reaction by the differential method."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LECTURE_RATE_DATA, fit_line, nonnegative, positive, rising, scope_error

CALC_ID = "mechanical/U-2101"


def _slope(t, c, i):
    """Slope at point i of the parabola through three neighbouring points."""
    j = min(max(i, 1), len(t) - 2)
    a, b, d = t[j - 1], t[j], t[j + 1]
    x = t[i]
    return (
        c[j - 1] * (2.0 * x - b - d) / ((a - b) * (a - d))
        + c[j] * (2.0 * x - a - d) / ((b - a) * (b - d))
        + c[j + 1] * (2.0 * x - a - b) / ((d - a) * (d - b))
    )


def _formula(v, ctx):
    t = [r["time"] for r in v["measurements"]]
    c = [r["concentration"] for r in v["measurements"]]
    rising(CALC_ID, t, "the time")
    rates = [-_slope(t, c, i) for i in range(len(t))]
    used = [(math.log(a), math.log(r)) for a, r in zip(c, rates, strict=True) if r > 0.0]
    if len(used) < 3 or len({x for x, _ in used}) < 2:
        raise scope_error(CALC_ID, "fewer than three points show a falling concentration.", "Check the readings.")
    if len(used) < len(t):
        ctx.warn("points_left_out", "Some points do not show a falling concentration and were left out.")
    order, start, fit = fit_line([x for x, _ in used], [y for _, y in used])
    near = math.floor(2.0 * order + 0.5) / 2.0
    out = {
        "order": order,
        "rate_constant": math.exp(start),
        "correlation": fit,
        "order_near": near,
        "constant_near": math.exp(sum(y - near * x for x, y in used) / len(used)),
        "points_used": len(used),
    }
    if rates[0] > 0.0:
        out["rate_first"] = rates[0]
    if fit < 0.9:
        ctx.warn("poor_fit", "The points do not lie on a line: scatter, or no power law.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Order and rate constant by the differential method",
        version="1.0.0",
        summary=(
            "Order of a reaction and rate constant from concentrations measured in a batch test: slopes of the "
            "curve by three-point formulas, then a line of best fit through the logarithms of rate and "
            "concentration."
        ),
        keywords=(
            "differential method of analysis",
            "reaction order from data",
            "rate law from batch data",
            "log rate log concentration",
            "kinetics data regression",
            "微分法",
            "反应级数",
            "动力学数据处理",
            "速率方程拟合",
            "间歇实验",
        ),
        inputs=(
            Param(
                "measurements",
                "Concentration of the reactant over the time in a batch test at constant temperature.",
                kind="table",
                min_rows=4,
                max_rows=200,
                fields=(
                    nonnegative("time", "Time.", "min", "t_i"),
                    positive("concentration", "Concentration of the reactant.", "mol/L", "C_i"),
                ),
            ),
        ),
        outputs=(
            Output("order", "Order of the reaction.", "1", "n"),
            Output("rate_constant", "Rate constant for this order, with mol/L and min.", "1", "k"),
            Output("correlation", "Coefficient of determination of the line.", "1", "r_2"),
            Output("order_near", "Nearest order in steps of one half.", "1", "n_h"),
            Output("constant_near", "Best rate constant for the nearest order, with mol/L and min.", "1", "k_h"),
            Output("rate_first", "Rate at the first time.", "mol/(L*min)", "r_1"),
            Output("points_used", "Points with a falling concentration that were used.", "1", "N"),
        ),
        formulas=(
            "r_i = −dC/dt from the parabola through three neighbouring points",
            "ln r = ln k + n·ln C",
            "ln k_h = mean of (ln r − n_h·ln C)",
        ),
        assumptions=(
            (
                "Constant volume and temperature, and only this reactant has an influence: the others are in large "
                "excess or in a fixed ratio."
            ),
        ),
        limitations=(
            (
                "Slopes make the scatter of the measurements larger. Compare with mechanical/U-2102, which works "
                "without slopes."
            ),
            "Points close to equilibrium or near the limit of the analysis spoil the order.",
        ),
        sources=(LECTURE_RATE_DATA,),
        related=(
            "mechanical/U-2102",
            "mechanical/U-2002",
            "mechanical/U-2004",
            "mechanical/U-3001",
        ),
        formula=_formula,
    )
)
