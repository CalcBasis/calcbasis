"""mechanical/U-4106 — conversion of the fully segregated reactor."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    RATE_INTEGRAL,
    RTD_CHAPTER,
    RULE,
    curve_integral,
    moment_integral,
    nonnegative,
    rising,
    scope_error,
)
from ._kinetics import KINETICS, RATE_LAWS, rate_law

CALC_ID = "mechanical/U-4106"


def _formula(v, ctx):
    law = rate_law(CALC_ID, v)
    t, c, rule = [r["time"] for r in v["curve"]], [r["tracer"] for r in v["curve"]], v["rule"]
    rising(CALC_ID, t, "time")
    area = curve_integral(t, c, rule)
    if area <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the curve has no area.", hint="Check tracer.")
    mean = moment_integral(t, c, lambda a: a, rule) / area
    if mean <= 0.0:
        raise scope_error(CALC_ID, "the mean residence time is not positive.", "Use rule = trapezoid or more points.")
    x = moment_integral(t, c, lambda a: law.conversion(law.speed * a), rule) / area
    if not 0.0 <= x <= law.limit:
        raise scope_error(CALC_ID, "the parabolas overshoot on this curve.", "Use rule = trapezoid or more points.")
    out = {
        "conversion": x,
        "conversion_tube": law.conversion(law.speed * mean),
        "conversion_tank": law.tank(law.speed * mean),
        "mean_time": mean,
        "variance": moment_integral(t, c, lambda a: (a - mean) ** 2, rule) / area / mean**2,
    }
    if x < law.limit * (1.0 - 1e-12):
        out["equivalent_time"] = law.integral(x) / law.speed
    if max(c[-1], 0.0) > 0.05 * max(c):
        ctx.warn("curve_cut_off", "The curve ends above 5 % of its peak: the tail is missing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conversion from a measured residence time distribution (segregation model)",
        version="1.0.0",
        summary=(
            "Conversion of a real reactor in which small portions of the liquid pass without mixing with each "
            "other, from a measured tracer curve and any rate law, compared with an ideal tube and an ideal tank."
        ),
        keywords=(
            "segregation model",
            "segregated flow conversion",
            "conversion from RTD",
            "macrofluid",
            "mean conversion residence time distribution",
            "完全离析模型",
            "由停留时间分布求转化率",
            "宏观流体",
            "离析流",
            "平均转化率",
        ),
        inputs=(
            Param(
                "curve",
                "Tracer curve at the outlet after a pulse, from the first to the last trace.",
                kind="table",
                min_rows=3,
                max_rows=200,
                fields=(
                    nonnegative("time", "Time after the pulse.", "min", "t_i"),
                    nonnegative(
                        "tracer", "Tracer concentration or signal less the background, or the values of E.", "1", "c_i"
                    ),
                ),
            ),
            *KINETICS,
            RULE,
        ),
        outputs=(
            Output("conversion", "Mean conversion of the segregated reactor.", "1", "X_s"),
            Output("conversion_tube", "Conversion of an ideal tube with the same mean residence time.", "1", "X_p"),
            Output(
                "conversion_tank", "Conversion of an ideal stirred tank with the same mean residence time.", "1", "X_t"
            ),
            Output("mean_time", "Mean residence time.", "min", "t_m"),
            Output("variance", "Variance over the square of the mean residence time.", "1", "σ_r"),
            Output(
                "equivalent_time", "Residence time of an ideal tube with the conversion of the reactor.", "min", "t_q"
            ),
        ),
        formulas=(
            *RATE_LAWS,
            "E(t) = c(t)/∫c dt, t_m = ∫t·E dt, σ_r = ∫(t − t_m)²·E dt/t_m²",
            "X_s = ∫X(t)·E dt, G(X(t)) = s·t, G = ∫dX/g",
        ),
        assumptions=(
            (
                "Each portion of the liquid reacts like a small batch for its own time in the reactor. Constant "
                "density and temperature."
            ),
        ),
        limitations=(
            (
                "For a first order reaction the result is exact for any mixing. For an order above 1 it is the "
                "highest, between 0 and 1 the lowest conversion that the curve allows."
            ),
            "A tail that was not measured makes the mean time and the conversion too low.",
            "Not for reactants fed separately.",
        ),
        sources=(
            RTD_CHAPTER,
            RATE_INTEGRAL,
        ),
        related=(
            "mechanical/U-4001",
            "mechanical/U-4101",
            "mechanical/U-4103",
            "mechanical/U-4110",
        ),
        formula=_formula,
    )
)
