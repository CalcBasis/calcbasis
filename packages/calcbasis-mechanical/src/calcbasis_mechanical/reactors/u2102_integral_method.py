"""mechanical/U-2102 — order of reaction by the integral method and half-lives."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    LECTURE_RATE_DATA,
    RATE_INTEGRAL,
    fit_line,
    nonnegative,
    one_of,
    positive,
    rising,
    scope_error,
)

CALC_ID = "mechanical/U-2102"


ORDERS = (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0)


def _transform(c, n):
    return -math.log(c) if n == 1.0 else (c ** (1.0 - n) - 1.0) / (n - 1.0)


def _formula(v, ctx):
    if one_of(CALC_ID, v, ("measurements", "half_lives")) == "half_lives":
        if v["order"] is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: half-lives give the order themselves.", hint="Leave order out."
            )
        x = [math.log(r["start"]) for r in v["half_lives"]]
        y = [math.log(r["half_life"]) for r in v["half_lives"]]
        if max(x) - min(x) < 0.05:
            raise scope_error(CALC_ID, "the start concentrations are all the same.", "Measure at different ones.")
        slope, cut, fit = fit_line(x, y)
        n = 1.0 - slope
        m = n - 1.0
        top = math.log(2.0) if abs(m) < 1e-9 else math.expm1(m * math.log(2.0)) / m
        out = {"order_result": n, "rate_constant": top / math.exp(cut)}
        if len(x) > 2 and abs(slope) > 1e-9:
            out["correlation"] = fit
        return out
    t = [r["time"] for r in v["measurements"]]
    c = [r["concentration"] for r in v["measurements"]]
    rising(CALC_ID, t, "the time")
    if min(c) == max(c):
        raise scope_error(CALC_ID, "the concentration does not change.", "Check the readings.")

    def fit(n):
        return fit_line(t, [_transform(a, n) for a in c])

    order = v["order"] if v["order"] is not None else max(ORDERS, key=lambda n: fit(n)[2])
    speed, start, share = fit(order)
    if speed <= 0.0:
        raise scope_error(CALC_ID, "the concentration rises with the time.", "Give the readings of the reactant.")
    out = {"order_result": order, "rate_constant": speed, "correlation": share}
    if order == 1.0:
        out["start_fitted"] = math.exp(-start)
    elif 1.0 + (order - 1.0) * start > 0.0:
        out["start_fitted"] = (1.0 + (order - 1.0) * start) ** (1.0 / (1.0 - order))
    for i in range(4):
        out[f"fit_{i}"] = fit(float(i))[2]
    if min(c) > 0.5 * max(c):
        ctx.warn("low_conversion", "Less than half of the reactant reacted: the orders can hardly be told apart.")
    if share < 0.95:
        ctx.warn("poor_fit", "The points do not lie on a line with this order.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Order and rate constant by the integral method or from half-lives",
        version="1.0.0",
        summary=(
            "Tests the orders 0 to 3 on concentrations measured in a batch test and gives the best one with its "
            "rate constant, or finds order and rate constant from half-lives at several start concentrations."
        ),
        keywords=(
            "integral method kinetics",
            "reaction order test",
            "half-life method",
            "first order plot",
            "second order plot",
            "rate constant from batch test",
            "积分法",
            "半衰期法",
            "反应级数",
            "速率常数拟合",
            "一级反应",
            "二级反应",
        ),
        inputs=(
            Param(
                "measurements",
                "Concentration of the reactant over the time in a batch test at constant temperature.",
                kind="table",
                min_rows=3,
                max_rows=200,
                fields=(
                    nonnegative("time", "Time.", "min", "t_i"),
                    positive("concentration", "Concentration of the reactant.", "mol/L", "C_i"),
                ),
                required=False,
            ),
            Param(
                "order",
                "Order to be used; without it the best of 0, 0.5, 1, 1.5, 2, 2.5 and 3 is taken.",
                unit="1",
                symbol="n_g",
                hard_min=0.0,
                hard_max=4.0,
                required=False,
            ),
            Param(
                "half_lives",
                "Half-lives measured with different start concentrations, instead of the readings above.",
                kind="table",
                min_rows=2,
                max_rows=50,
                required=False,
                fields=(
                    positive("start", "Concentration at the start.", "mol/L", "C_0"),
                    positive("half_life", "Time until half of it is left.", "min", "t_h"),
                ),
            ),
        ),
        outputs=(
            Output("order_result", "Order of the reaction.", "1", "n"),
            Output("rate_constant", "Rate constant for this order, with mol/L and min.", "1", "k"),
            Output("correlation", "Coefficient of determination of the line.", "1", "r_2"),
            Output("start_fitted", "Concentration at the time zero on the fitted curve.", "mol/L", "C_f"),
            Output("fit_0", "Coefficient of determination with order 0.", "1", "r_20"),
            Output("fit_1", "Coefficient of determination with order 1.", "1", "r_21"),
            Output("fit_2", "Coefficient of determination with order 2.", "1", "r_22"),
            Output("fit_3", "Coefficient of determination with order 3.", "1", "r_23"),
        ),
        formulas=(
            "G = (C^(1−n) − 1)/(n − 1), or −ln C for n = 1: G = G_0 + k·t",
            "t_h = (2^(n−1) − 1)/[k·(n − 1)·C_0^(n−1)], or ln 2/k for n = 1",
            "ln t_h = constant + (1 − n)·ln C_0",
        ),
        assumptions=("Constant volume and temperature, one reactant or a fixed ratio of the reactants.",),
        limitations=(
            "Orders can only be told apart if the conversion in the test is high, better above 70 %.",
            "A reaction that stops at equilibrium needs mechanical/U-2004.",
        ),
        sources=(
            LECTURE_RATE_DATA,
            RATE_INTEGRAL,
        ),
        related=(
            "mechanical/U-2101",
            "mechanical/U-2002",
            "mechanical/U-2004",
            "mechanical/U-3001",
        ),
        formula=_formula,
    )
)
