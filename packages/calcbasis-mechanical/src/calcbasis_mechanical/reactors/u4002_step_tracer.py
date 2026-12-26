"""mechanical/U-4002 — residence time distribution from a step of tracer."""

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
    own,
    positive,
    rising,
    scope_error,
)

CALC_ID = "mechanical/U-4002"


def _formula(v, ctx):
    t = [r["time"] for r in v["measurements"]]
    rising(CALC_ID, t, "the time")
    rest = [r["concentration"] / v["step_concentration"] for r in v["measurements"]]
    if v["step"] == "on":
        rest = [1.0 - a for a in rest]
    if min(rest) < -0.1 or max(rest) > 1.1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tracer passes the concentration of the feed by more than 10 %.",
            hint="Check step_concentration, or choose the other kind of step.",
        )
    start = t[0]
    mean = start + curve_integral(t, rest, v["rule"])
    second = start**2 + 2.0 * moment_integral(t, rest, lambda a: a, v["rule"])
    variance = second - mean * mean
    if mean <= 0.0 or variance <= 0.0:
        raise scope_error(CALC_ID, "the readings are too few for this rule.", "Add readings or set rule to trapezoid.")
    out = {
        "mean_time": mean,
        "variance": variance,
        "deviation": math.sqrt(variance),
        "tanks": mean * mean / variance,
        "share_end": 1.0 - rest[-1],
    }
    for share in (10, 50, 90):
        level = 1.0 - share / 100.0
        for i in range(1, len(t)):
            if rest[i - 1] > level >= rest[i]:
                out[f"time_{share}"] = t[i - 1] + (t[i] - t[i - 1]) * (rest[i - 1] - level) / (rest[i - 1] - rest[i])
                break
    if rest[0] < 0.95:
        ctx.warn("late_start", "More than 5 % had left before the first reading. Add earlier readings.")
    if abs(rest[-1]) > 0.02:
        ctx.warn("not_steady", "The last reading is more than 2 % off the new steady state: mean and variance are off.")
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
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Residence time distribution from a step of tracer",
        version="1.0.0",
        summary=(
            "Mean residence time, variance, first arrival and dead volume from the outlet concentration after "
            "tracer is switched on for good, or after it is switched off and washes out."
        ),
        keywords=(
            "step tracer test",
            "F curve",
            "cumulative residence time distribution",
            "washout curve",
            "tracer step input mean time",
            "阶跃示踪",
            "F曲线",
            "累积停留时间分布",
            "冲洗曲线",
            "阶跃法",
        ),
        inputs=(
            Param(
                "measurements",
                "Tracer at the outlet over the time since the switch, from the first change to the new steady state.",
                kind="table",
                min_rows=4,
                max_rows=200,
                fields=(
                    nonnegative("time", "Time since the switch.", "min", "t_i"),
                    nonnegative("concentration", "Tracer above the background.", "g/m**3", "C_i"),
                ),
            ),
            positive("step_concentration", "Tracer in the feed while it is on.", "g/m**3", "C_0"),
            Param(
                "step",
                "Tracer switched on, or switched off after a steady state.",
                kind="choice",
                choices=("on", "off"),
                default="on",
                default_reason="usual test",
            ),
            positive(
                "volume", "Volume of the reactor that holds fluid, for the dead share.", "m**3", "V", required=False
            ),
            positive("flow", "Volume flow through the reactor.", "m**3/h", "q", required=False),
            RULE,
        ),
        outputs=(
            Output("mean_time", "Mean residence time.", "min", "t_m"),
            Output("variance", "Variance.", "min**2", "σ_2"),
            Output("deviation", "Standard deviation.", "min", "σ"),
            Output("tanks", "Number of equal stirred tanks in series with the same spread.", "1", "N"),
            Output("space_time", "Space time, volume over flow.", "min", "τ"),
            Output("dead_share", "Share of the volume that the flow does not reach.", "1", "x_d"),
            Output("time_10", "Time after which 10 % of the fluid has left.", "min", "t_10"),
            Output("time_50", "Time after which half has left.", "min", "t_50"),
            Output("time_90", "Time after which 90 % has left.", "min", "t_90"),
            Output("share_end", "Share that has left at the last reading.", "1", "F_e"),
        ),
        formulas=(
            "F = C/C_0 (on), F = 1 − C/C_0 (off)",
            "t_m = ∫(1 − F) dt",
            "σ_2 = 2·∫t·(1 − F) dt − t_m², σ = √σ_2",
            "τ = 60·V/q, x_d = 1 − t_m/τ, N = t_m²/σ_2",
            "t_10, t_50, t_90: F = 0.1, 0.5, 0.9 on straight lines between the readings",
        ),
        assumptions=(
            (
                "Steady flow, constant density, and a tracer that behaves like the fluid and does not react. Before "
                "the first reading nothing has left."
            ),
        ),
        limitations=(
            "Readings that are cut off before the new steady state give a mean time that is too short.",
            "The step needs much tracer; for large plants a pulse is cheaper, see mechanical/U-4001.",
        ),
        sources=(
            RTD_CHAPTER,
            own(
                "Moments of the cumulative curve",
                "Mean and variance derived from the cumulative curve by partial integration.",
            ),
        ),
        related=(
            "mechanical/U-4001",
            "mechanical/U-4003",
            "mechanical/U-4101",
        ),
        formula=_formula,
    )
)
