"""mechanical/U-2103 — orders by initial rates."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/U-2103"


def _formula(v, ctx):
    rows = v["measurements"]
    letters = "abc"
    x = [[math.log(r[f"concentration_{n}"]) for r in rows] for n in letters]
    y = [math.log(r["rate"]) for r in rows]
    count = len(rows)
    mean_y = sum(y) / count
    means = [sum(c) / count for c in x]
    used = [i for i in range(3) if max(x[i]) - min(x[i]) > 1e-9]
    if not used:
        raise scope_error(CALC_ID, "no concentration changes.", "Vary at least one concentration.")
    if count < len(used) + 1:
        raise scope_error(CALC_ID, "there are too few tests.", "Give one test more than there are orders.")
    left = [[a - means[i] for a in x[i]] for i in used]
    size = len(used)
    matrix = [
        [sum(p * q for p, q in zip(left[i], left[j], strict=True)) for j in range(size)]
        + [sum(p * (q - mean_y) for p, q in zip(left[i], y, strict=True))]
        for i in range(size)
    ]
    scale = [matrix[i][i] for i in range(size)]
    for i in range(size):
        # What is left of a column after the others are taken out: nearly nothing if they change together.
        if matrix[i][i] < 1e-9 * scale[i]:
            raise scope_error(CALC_ID, "two concentrations change together.", "Vary them on their own.")
        for j in range(size):
            if j != i:
                factor = matrix[j][i] / matrix[i][i]
                matrix[j] = [a - factor * b for a, b in zip(matrix[j], matrix[i], strict=True)]
    orders = {i: matrix[k][size] / matrix[k][k] for k, i in enumerate(used)}
    log_k = mean_y - sum(n * means[i] for i, n in orders.items())
    if abs(log_k) > 600.0:
        raise scope_error(CALC_ID, "the fit leaves the range of numbers.", "Check the data.")
    fitted = [log_k + sum(n * x[i][j] for i, n in orders.items()) for j in range(count)]
    rest = sum((a - b) ** 2 for a, b in zip(y, fitted, strict=True))
    whole = sum((a - mean_y) ** 2 for a in y)
    out = {f"order_{letters[i]}": n for i, n in orders.items()}
    out |= {
        "order_total": sum(orders.values()),
        "rate_constant": math.exp(log_k),
        "r_squared": 1.0 - rest / whole if whole > 0.0 else 0.0,
        "largest_deviation": max(abs(math.expm1(a - b)) for a, b in zip(y, fitted, strict=True)),
    }
    if count == size + 1:
        ctx.warn("no_spare_test", "As many tests as unknowns: the fit is exact and says nothing about its error.")
    if out["largest_deviation"] > 0.2:
        ctx.warn("scatter", "A rate is off by more than 20 %: check the test or the form of the rate law.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Orders in several reactants from initial rates",
        version="1.0.0",
        summary=(
            "Rate constant and the order in up to three reactants from initial rates at different concentrations, "
            "by a least squares fit of the logarithms, with the scatter and the largest deviation."
        ),
        keywords=(
            "initial rate method",
            "reaction orders regression",
            "power law kinetics fit",
            "multiple reactants order",
            "rate law from experiments",
            "初始速率法",
            "反应级数",
            "对数回归",
            "幂函数速率方程",
            "多组分动力学",
        ),
        inputs=(
            Param(
                "measurements",
                "One row for each test. Leave out the concentrations of reactants that do not exist.",
                kind="table",
                min_rows=2,
                max_rows=60,
                fields=(
                    positive("concentration_a", "Concentration of A.", "mol/L", "C_A"),
                    positive(
                        "concentration_b",
                        "Concentration of B.",
                        "mol/L",
                        "C_B",
                        default=1.0,
                        default_reason="no such reactant",
                    ),
                    positive(
                        "concentration_c",
                        "Concentration of a third reactant or catalyst.",
                        "mol/L",
                        "C_C",
                        default=1.0,
                        default_reason="no such reactant",
                    ),
                    positive("rate", "Initial rate.", "mol/(L*min)", "r_i"),
                ),
            ),
        ),
        outputs=(
            Output("order_a", "Order in A.", "1", "a"),
            Output("order_b", "Order in B.", "1", "b"),
            Output("order_c", "Order in the third reactant.", "1", "c"),
            Output("order_total", "Sum of the orders.", "1", "n_t"),
            Output("rate_constant", "Rate constant for concentrations in mol/L and rates in mol/(L·min).", "1", "k"),
            Output("r_squared", "Share of the variation of the logarithms that the fit explains.", "1", "r_2"),
            Output(
                "largest_deviation", "Largest deviation of a measured from a calculated rate, relative.", "1", "e_m"
            ),
        ),
        formulas=(
            "ln r_i = ln k + a·ln C_A + b·ln C_B + c·ln C_C",
            "Σ(ln r_i − ln r_calc)² → min",
            "e_m = max |r_i/r_calc − 1|",
        ),
        assumptions=(
            (
                "Power law without a reverse reaction. The rates belong to the start, where the concentrations are "
                "known and no product slows the reaction."
            ),
            "Every rate has about the same relative error.",
        ),
        limitations=(
            (
                "A reactant whose concentration does not change between the tests has no order; it is left out and "
                "becomes part of the constant."
            ),
            "Orders far from simple numbers point to adsorption or several steps.",
        ),
        sources=(
            own(
                "Least squares on the logarithms",
                "Normal equations of the linear fit, solved by elimination on centred values.",
            ),
        ),
        related=(
            "mechanical/U-2101",
            "mechanical/U-2102",
            "mechanical/U-2201",
        ),
        formula=_formula,
    )
)
