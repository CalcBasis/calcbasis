"""mechanical/U-3002 — batch time from measured rates."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DESIGN_EQUATIONS, RULE, curve_integral, fraction, own, positive, rising, scope_error

CALC_ID = "mechanical/U-3002"


def _formula(v, ctx):
    x = [r["conversion"] for r in v["rates"]]
    rising(CALC_ID, x, "the conversion")
    y = [1.0 / r["rate"] for r in v["rates"]]
    c0 = v["concentration"]
    lines = c0 * curve_integral(x, y, "trapezoid")
    time = c0 * curve_integral(x, y, v["rule"])
    if time <= 0.0:
        raise scope_error(CALC_ID, "the parabolas do not fit the points.", "Set rule to trapezoid.")
    if abs(time - lines) > 0.05 * lines:
        ctx.warn("coarse_table", "The two rules differ by more than 5 %. Add points where the rate changes fast.")
    return {
        "time_result": time,
        "time_lines": lines,
        "mean_rate": c0 * (x[-1] - x[0]) / time,
        "concentration_out": c0 * (1.0 - x[-1]),
        "conversion_change": x[-1] - x[0],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Batch reaction time from a table of rates",
        version="1.0.0",
        summary=(
            "Reaction time of a batch by numerical integration of measured rates over the conversion, for rate "
            "laws that have no simple form or are known only from tests."
        ),
        keywords=(
            "batch time numerical integration",
            "rate data batch reactor",
            "Simpson rule reaction time",
            "reciprocal rate plot",
            "measured reaction rate table",
            "间歇反应时间数值积分",
            "速率数据",
            "辛普森积分",
            "反应速率表",
            "图解积分",
        ),
        inputs=(
            positive("concentration", "Concentration of A at the start.", "mol/L", "C_A0"),
            Param(
                "rates",
                "Rate of A at rising conversions, from the start to the end of the batch.",
                kind="table",
                min_rows=2,
                max_rows=100,
                fields=(
                    fraction("conversion", "Conversion of A.", "X_i"),
                    positive("rate", "Rate of A at this conversion.", "mol/(L*min)", "r_i"),
                ),
            ),
            RULE,
        ),
        outputs=(
            Output("time_result", "Time from the first to the last conversion.", "min", "t"),
            Output("time_lines", "Time with straight lines between the points of 1/r.", "min", "t_s"),
            Output("mean_rate", "Mean rate.", "mol/(L*min)", "r_m"),
            Output("concentration_out", "Concentration of A at the end.", "mol/L", "C_A"),
            Output("conversion_change", "Conversion gained.", "1", "Δ X"),
        ),
        formulas=(
            "t = C_A0·∫dX/r",
            "t_s = C_A0·Σ(X_{i+1} − X_i)·(1/r_{i+1} + 1/r_i)/2",
            "r_m = C_A0·ΔX/t, C_A = C_A0·(1 − X_N)",
        ),
        assumptions=(
            (
                "Constant volume. The rates belong to the temperature and composition that the batch has at each "
                "conversion."
            ),
        ),
        limitations=(
            (
                "Close to full conversion the rate falls steeply; put more points there. If the two times differ by "
                "more than a few percent the table is too coarse."
            ),
        ),
        sources=(
            DESIGN_EQUATIONS,
            own(
                "Numerical integration",
                "The rule of Simpson for points with any spacing, derived from the parabola through three points.",
            ),
        ),
        related=(
            "mechanical/U-3001",
            "mechanical/U-3203",
        ),
        formula=_formula,
    )
)
