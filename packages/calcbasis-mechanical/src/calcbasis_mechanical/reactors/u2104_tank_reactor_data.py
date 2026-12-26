"""mechanical/U-2104 — kinetics from stirred tank tests."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LECTURE_RATE_DATA, fit_line, own, positive, scope_error

CALC_ID = "mechanical/U-2104"


def _formula(v, ctx):
    stirred = v["reactor"] == "stirred"
    x, y, conversions = [], [], []
    for r in v["measurements"]:
        used = r["feed"] - r["outlet"]
        if used <= 0.0:
            raise scope_error(CALC_ID, "an outlet is not below its feed.", "Check the rows.")
        x.append(math.log(r["outlet"] if stirred else (r["feed"] + r["outlet"]) / 2.0))
        y.append(math.log(used / r["space_time"]))
        conversions.append(used / r["feed"])
    if max(x) - min(x) < 1e-9:
        raise scope_error(CALC_ID, "all tests have the same concentration.", "Vary feed or space time.")
    order, log_k, fit = fit_line(x, y)
    if abs(log_k) > 600.0:
        raise scope_error(CALC_ID, "the fit leaves the range of numbers.", "Check the data.")
    if not stirred and max(conversions) > 0.1:
        ctx.warn("not_differential", "Conversion above 10 %: the reactor is not differential, take smaller steps.")
    if len(x) == 2:
        ctx.warn("no_spare_test", "Two tests only: the fit is exact and says nothing about its error.")
    elif fit < 0.95:
        ctx.warn("scatter", "The points scatter around the line: check the tests or the form of the rate law.")
    return {
        "order": order,
        "rate_constant": math.exp(log_k),
        "r_squared": fit,
        "lowest_rate": math.exp(min(y)),
        "highest_rate": math.exp(max(y)),
        "largest_conversion": max(conversions),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Order and rate constant from tests in a stirred tank or differential reactor",
        version="1.0.0",
        summary=(
            "Rate in each steady test of a stirred tank from feed, outlet and space time, and the order and rate "
            "constant by a fit of the logarithms; also for a differential reactor with small conversion."
        ),
        keywords=(
            "CSTR kinetics data",
            "differential reactor",
            "rate from stirred tank",
            "order from steady state data",
            "kinetic experiments flow",
            "连续釜动力学",
            "微分反应器",
            "由试验求速率",
            "反应级数拟合",
            "无梯度反应器",
        ),
        inputs=(
            Param(
                "measurements",
                "One row for each steady state.",
                kind="table",
                min_rows=2,
                max_rows=60,
                fields=(
                    positive("feed", "Concentration of A in the feed.", "mol/L", "C_f"),
                    positive("outlet", "Concentration of A at the outlet.", "mol/L", "C_o"),
                    positive("space_time", "Volume over volume flow.", "min", "τ_i"),
                ),
            ),
            Param(
                "reactor",
                "Stirred tank, where the outlet concentration rules, or differential reactor, where the mean of feed and outlet does.",
                kind="choice",
                choices=("stirred", "differential"),
                default="stirred",
                default_reason="also holds for reactors with strong recycle",
            ),
        ),
        outputs=(
            Output("order", "Order in A.", "1", "n"),
            Output("rate_constant", "Rate constant for concentrations in mol/L and rates in mol/(L·min).", "1", "k"),
            Output("r_squared", "Share of the variation of the logarithms that the fit explains.", "1", "r_2"),
            Output("lowest_rate", "Lowest rate measured.", "mol/(L*min)", "r_l"),
            Output("highest_rate", "Highest rate measured.", "mol/(L*min)", "r_h"),
            Output("largest_conversion", "Highest conversion in the tests.", "1", "X_h"),
        ),
        formulas=(
            "r_i = (C_f − C_o)/τ_i",
            "C_i = C_o (stirred), (C_f + C_o)/2 (differential)",
            "ln r_i = ln k + n·ln C_i",
        ),
        assumptions=("Constant density, one temperature, steady state.",),
        limitations=(
            (
                "In a differential reactor keep the conversion below about 10 %: the difference of two nearly equal "
                "concentrations is then uncertain, above it the mean is not good enough."
            ),
            "A reverse reaction or a product that slows the reaction needs another rate law.",
        ),
        sources=(
            own("Mole balance of a stirred tank", "The rate follows from the balance without any integration."),
            LECTURE_RATE_DATA,
        ),
        related=(
            "mechanical/U-2101",
            "mechanical/U-3101",
            "mechanical/U-2103",
        ),
        formula=_formula,
    )
)
