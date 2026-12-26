"""mechanical/U-4001 — residence time distribution from a pulse of tracer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    RTD_CHAPTER,
    RULE,
    curve_integral,
    missing,
    moment_integral,
    nonnegative,
    positive,
    rising,
    scope_error,
)

CALC_ID = "mechanical/U-4001"


def _formula(v, ctx):
    t = [r["time"] for r in v["measurements"]]
    c = [r["concentration"] for r in v["measurements"]]
    rising(CALC_ID, t, "the time")
    rule = v["rule"]
    area = curve_integral(t, c, rule)
    if area <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: there is no tracer in the readings.", hint="Check them.")

    def moment(f):
        return moment_integral(t, c, f, rule) / area

    mean = moment(lambda a: a)
    variance = moment(lambda a: (a - mean) ** 2)
    if variance <= 0.0 or mean <= 0.0:
        raise scope_error(CALC_ID, "the readings are too few for this rule.", "Add readings or set rule to trapezoid.")
    sigma = math.sqrt(variance)
    out = {
        "mean_time": mean,
        "variance": variance,
        "deviation": sigma,
        "tanks": mean * mean / variance,
        "skewness": moment(lambda a: (a - mean) ** 3) / sigma**3,
        "area": area,
        "peak_time": t[max(range(len(c)), key=c.__getitem__)],
    }
    if c[-1] > 0.05 * max(c):
        ctx.warn(
            "tail_cut_off", "The last reading is above 5 % of the peak: the tail is cut off, mean and variance are low."
        )
    if (v["volume"] is None) != (v["flow"] is None):
        raise missing(CALC_ID, "the space time needs volume and flow.", "Give both or none.")
    if v["volume"] is not None:
        tau = 60.0 * v["volume"] / v["flow"]
        out["space_time"], out["dead_share"] = tau, 1.0 - mean / tau
        if mean > 1.05 * tau:
            ctx.warn(
                "mean_above_space_time",
                "The mean time is longer than volume over flow: check the flow, the volume and the start of the clock, "
                "or tracer clings to the walls.",
            )
    if v["tracer_mass"] is not None:
        if v["flow"] is None:
            raise missing(CALC_ID, "the recovery needs flow and volume.", "Give both.")
        out["recovery"] = v["flow"] / 60.0 * area / v["tracer_mass"]
        if not 0.9 <= out["recovery"] <= 1.1:
            ctx.warn("recovery", "The recovery is more than 10 % off. Check flow, background and tracer.")
    if v["time"] is not None:
        end = v["time"]
        if end >= t[-1]:
            out["share_before"] = 1.0
        elif end <= t[0]:
            out["share_before"] = 0.0
        else:
            i = next(k for k, a in enumerate(t) if a > end)
            level = c[i - 1] + (c[i] - c[i - 1]) * (end - t[i - 1]) / (t[i] - t[i - 1])
            part = curve_integral(t[:i], c[:i], rule) + (end - t[i - 1]) * (c[i - 1] + level) / 2.0
            out["share_before"] = min(max(part / area, 0.0), 1.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Residence time distribution from a pulse of tracer",
        version="1.0.0",
        summary=(
            "Mean residence time, variance and skewness from the tracer concentrations measured at the outlet "
            "after a pulse, with the tracer recovered, the dead volume and the share of fluid that leaves before "
            "a given time."
        ),
        keywords=(
            "residence time distribution",
            "RTD pulse test",
            "E curve",
            "mean residence time tracer",
            "tracer test variance",
            "dead volume tracer",
            "tracer recovery",
            "停留时间分布",
            "脉冲示踪",
            "E曲线",
            "平均停留时间",
            "示踪试验",
            "死区",
        ),
        inputs=(
            Param(
                "measurements",
                "Tracer at the outlet over the time since the pulse, from zero to zero.",
                kind="table",
                min_rows=4,
                max_rows=200,
                fields=(
                    nonnegative("time", "Time since the pulse.", "min", "t_i"),
                    nonnegative("concentration", "Tracer above the background.", "g/m**3", "C_i"),
                ),
            ),
            positive(
                "volume", "Volume of the reactor that holds fluid, for the dead share.", "m**3", "V", required=False
            ),
            positive("flow", "Volume flow through the reactor.", "m**3/h", "q", required=False),
            positive(
                "tracer_mass",
                "Mass of the tracer put in, for the recovery; needs the flow.",
                "g",
                "m_T",
                required=False,
            ),
            nonnegative("time", "Time for which the share that has left is wanted.", "min", "t_g", required=False),
            RULE,
        ),
        outputs=(
            Output("mean_time", "Mean residence time.", "min", "t_m"),
            Output("variance", "Variance.", "min**2", "σ_2"),
            Output("deviation", "Standard deviation.", "min", "σ"),
            Output("tanks", "Number of equal stirred tanks in series with the same spread.", "1", "N"),
            Output("space_time", "Space time, volume over flow.", "min", "τ"),
            Output("dead_share", "Share of the volume that the flow does not reach.", "1", "x_d"),
            Output("skewness", "Skewness: above 0 with a long tail.", "1", "s_3"),
            Output("area", "Area below the tracer curve.", "g*min/m**3", "A_C"),
            Output("recovery", "Tracer found over tracer put in.", "1", "R_T"),
            Output("peak_time", "Time of the highest reading.", "min", "t_p"),
            Output("share_before", "Share of the fluid that leaves before the given time.", "1", "F"),
        ),
        formulas=(
            "A_C = ∫C dt, E = C/A_C",
            "t_m = ∫t·E dt, σ_2 = ∫(t − t_m)²·E dt, σ = √σ_2",
            "s_3 = ∫(t − t_m)³·E dt/σ³",
            "τ = 60·V/q, x_d = 1 − t_m/τ, N = t_m²/σ_2",
            "R_T = q·A_C/(60·m_T)",
            "F = ∫E dt from 0 to t_g",
        ),
        assumptions=(
            (
                "Steady flow, constant density, a pulse that is short against the residence time, and a tracer that "
                "behaves like the fluid and does not react."
            ),
        ),
        limitations=(
            "The tail weighs heavily on the variance: measure until the reading is below 1 % of the peak.",
            (
                "A recovery far from 1 points to a wrong flow, a wrong background or a tracer that sticks. Do not use "
                "the curve then."
            ),
        ),
        sources=(RTD_CHAPTER,),
        related=(
            "mechanical/U-4002",
            "mechanical/U-4003",
            "mechanical/U-4101",
            "mechanical/U-4102",
        ),
        formula=_formula,
    )
)
