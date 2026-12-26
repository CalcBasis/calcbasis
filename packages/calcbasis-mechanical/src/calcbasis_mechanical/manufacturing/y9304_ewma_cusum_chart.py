"""mechanical/Y-9304 — eWMA and CUSUM control charts."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NIST_CUSUM, NIST_EWMA

CALC_ID = "mechanical/Y-9304"


def _formula(v, ctx):
    target, sigma = v["target"], v["deviation"]
    values = [row["value"] for row in v["values"]]
    first, largest = 0, 0.0
    if v["chart"] == "ewma":
        band = v["limit_width"] * sigma * math.sqrt(v["weight"] / (2.0 - v["weight"]))
        state = target
        for i, x in enumerate(values, 1):
            state = v["weight"] * x + (1.0 - v["weight"]) * state
            largest = max(largest, abs(state - target))
            if not first and abs(state - target) > band:
                first = i
        out = {"last_value": state, "upper_limit": target + band, "lower_limit": target - band}
    else:
        allowance, limit = v["allowance"] * sigma, v["decision"] * sigma
        high = low = 0.0
        for i, x in enumerate(values, 1):
            high = max(0.0, high + x - target - allowance)
            low = max(0.0, low + target - allowance - x)
            largest = max(largest, high, low)
            if not first and max(high, low) > limit:
                first = i
        out = {"last_high": high, "last_low": low, "decision_limit": limit}
    if first:
        ctx.warn("out_of_control", f"Value {first} gives the first signal: the process has moved from the target.")
    return out | {"largest": largest, "first_signal": first}


register(
    Calculation(
        id=CALC_ID,
        name="EWMA and CUSUM control charts",
        version="1.0.0",
        summary="Runs a series of values through an exponentially weighted mean chart or a tabular CUSUM chart and gives the last state, the limits and the first signal.",
        keywords=(
            "EWMA",
            "CUSUM",
            "control chart",
            "small shift",
            "exponentially weighted moving average",
            "累积和",
            "指数加权移动平均",
            "控制图",
            "微小偏移",
        ),
        inputs=(
            Param("chart", "Kind of chart.", kind="choice", choices=("ewma", "cusum")),
            Param(
                "values",
                "Values or subgroup means in order.",
                kind="table",
                fields=(Param("value", "Value.", symbol="x_i"),),
                min_rows=1,
                max_rows=200,
            ),
            Param("target", "Target or historical mean.", symbol="μ_0"),
            Param(
                "deviation",
                "Standard deviation of the plotted values: for subgroup means that of the mean.",
                symbol="σ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "weight",
                "Weight λ of the newest value in the EWMA.",
                symbol="λ",
                required=False,
                default=0.3,
                default_reason="usual range 0.2 to 0.3",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "limit_width",
                "Width of the EWMA limits in standard deviations.",
                symbol="k_E",
                required=False,
                default=3.0,
                default_reason="usual value",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowance",
                "CUSUM allowance k in standard deviations: half of the shift to find.",
                symbol="k_C",
                required=False,
                default=0.5,
                default_reason="finds a shift of one standard deviation",
                hard_min=0.0,
            ),
            Param(
                "decision",
                "CUSUM decision limit h in standard deviations.",
                symbol="h_C",
                required=False,
                default=5.0,
                default_reason="common choice; 4 to 5",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("last_value", "Last EWMA.", "1", "z_n"),
            Output("upper_limit", "Upper EWMA limit.", "1", "U_z"),
            Output("lower_limit", "Lower EWMA limit.", "1", "L_z"),
            Output("last_high", "Last upper CUSUM.", "1", "S_H"),
            Output("last_low", "Last lower CUSUM.", "1", "S_L"),
            Output("decision_limit", "Decision limit of the CUSUM.", "1", "H"),
            Output("largest", "Largest CUSUM, or largest distance of the EWMA from the target.", "1", "S_m"),
            Output("first_signal", "Number of the first value with a signal; 0 when there is none.", "1", "i_s"),
        ),
        formulas=(
            "z_i = λ·x_i + (1 − λ)·z_(i−1), z_0 = μ_0",
            "U_z, L_z = μ_0 ± k_E·σ·√(λ/(2 − λ))",
            "S_H = max(0, S_H + x_i − μ_0 − k_C·σ), S_L = max(0, S_L + μ_0 − k_C·σ − x_i)",
            "signal when S_H or S_L > H = h_C·σ",
        ),
        assumptions=(
            "The values are independent and nearly normal.",
            "The EWMA limits are those after many values; for the first few they are a little too wide.",
        ),
        limitations=(
            "Standard deviation and target come from a time without disturbance, not from the values tested.",
            "For large sudden shifts the chart of means reacts faster; use both.",
            "After a signal start the chart again.",
        ),
        sources=(
            NIST_EWMA,
            NIST_CUSUM,
        ),
        related=(
            "mechanical/Y-9301",
            "mechanical/M-1013",
        ),
        formula=_formula,
    )
)
