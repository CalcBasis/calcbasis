"""mechanical/Y-9301 — control limits of X-bar, R and s charts."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NIST_XBAR, scope_error

CALC_ID = "mechanical/Y-9301"


# subgroup size: A2, D3, D4
RANGE_FACTORS = {
    2: (1.880, 0.0, 3.267),
    3: (1.023, 0.0, 2.575),
    4: (0.729, 0.0, 2.282),
    5: (0.577, 0.0, 2.115),
    6: (0.483, 0.0, 2.004),
    7: (0.419, 0.076, 1.924),
    8: (0.373, 0.136, 1.864),
    9: (0.337, 0.184, 1.816),
    10: (0.308, 0.223, 1.777),
}


def _formula(v, ctx):
    n, spread = int(v["subgroup_size"]), v["mean_spread"]
    if v["spread"] == "range":
        if n > 10:
            raise scope_error(CALC_ID, "the range is a poor measure above 10 pieces.", "Use the standard deviation.")
        factor, low, high = RANGE_FACTORS[n]
        sigma = spread * factor * math.sqrt(n) / 3.0
    else:
        c4 = math.sqrt(2.0 / (n - 1)) * math.gamma(0.5 * n) / math.gamma(0.5 * (n - 1))
        factor = 3.0 / (c4 * math.sqrt(n))
        band = 3.0 * math.sqrt(1.0 - c4**2) / c4
        low, high = max(0.0, 1.0 - band), 1.0 + band
        sigma = spread / c4
    out = {
        "upper_mean": v["grand_mean"] + factor * spread,
        "lower_mean": v["grand_mean"] - factor * spread,
        "upper_spread": high * spread,
        "lower_spread": low * spread,
        "process_deviation": sigma,
        "mean_factor": factor,
    }
    checks = []
    if v["sample_mean"] is not None:
        checks.append(out["lower_mean"] <= v["sample_mean"] <= out["upper_mean"])
    if v["sample_spread"] is not None:
        checks.append(out["lower_spread"] <= v["sample_spread"] <= out["upper_spread"])
    if checks:
        out["signal"] = 0 if all(checks) else 1
        if not all(checks):
            ctx.warn("out_of_control", "The new subgroup is outside a control limit: look for a cause.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Control limits of X-bar, R and s charts",
        version="1.0.0",
        summary="Centre lines and three-sigma limits of the chart of means together with the chart of ranges or of standard deviations, and the standard deviation of the process.",
        keywords=(
            "control chart",
            "X-bar R chart",
            "X-bar s chart",
            "control limits",
            "SPC",
            "Shewhart",
            "控制图",
            "均值极差图",
            "控制限",
            "统计过程控制",
        ),
        inputs=(
            Param(
                "spread", "Measure of the spread inside the subgroups.", kind="choice", choices=("range", "deviation")
            ),
            Param("subgroup_size", "Pieces per subgroup.", symbol="n", hard_max=25.0, hard_min=2.0, whole=True),
            Param("grand_mean", "Mean of the subgroup means.", symbol="x_m"),
            Param(
                "mean_spread",
                "Mean range, or mean standard deviation, of the subgroups in the same unit.",
                symbol="w_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("sample_mean", "Mean of a new subgroup to check.", symbol="x_i", required=False),
            Param(
                "sample_spread",
                "Range or standard deviation of a new subgroup to check.",
                symbol="w_i",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("upper_mean", "Upper limit for the means.", "1", "U_x"),
            Output("lower_mean", "Lower limit for the means.", "1", "L_x"),
            Output("upper_spread", "Upper limit for the range or the deviation.", "1", "U_w"),
            Output("lower_spread", "Lower limit for the range or the deviation.", "1", "L_w"),
            Output("process_deviation", "Standard deviation of the process inside the subgroups.", "1", "σ_p"),
            Output("mean_factor", "Factor on the mean spread for the chart of means: A₂ or A₃.", "1", "A_n"),
            Output("signal", "1 when the new subgroup is outside a limit, else 0.", "1", "k_s"),
        ),
        formulas=(
            "U_x, L_x = x_m ± A_n·w_m",
            "U_w = D₄·w_m, L_w = D₃·w_m, σ_p = w_m·A₂·√n/3 (range)",
            "A_n = 3/(c₄·√n), U_w, L_w = w_m·(1 ± 3·√(1 − c₄²)/c₄) (deviation)",
            "c₄ = √(2/(n − 1))·Γ(n/2)/Γ((n − 1)/2)",
        ),
        assumptions=(
            "The values are independent and nearly normal.",
            "All numbers are given in one unit, such as mm or µm.",
        ),
        limitations=(
            "Control limits are not tolerances: a process in control can still make bad parts.",
            "Set the limits from at least 20 to 25 subgroups made without disturbance.",
            "Only the rule of one point outside the limits is checked.",
        ),
        sources=(NIST_XBAR,),
        related=(
            "mechanical/M-1013",
            "mechanical/Y-9304",
            "mechanical/Y-9302",
            "mechanical/Y-9401",
        ),
        formula=_formula,
    )
)
