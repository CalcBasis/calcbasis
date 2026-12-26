"""mechanical/U-3004 — best batch time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import RATE_INTEGRAL, bisect, nonnegative, own, positive, scope_error
from ._kinetics import CONCENTRATION, ORDER, RATE_CONSTANTS, RateLaw

CALC_ID = "mechanical/U-3004"


def _formula(v, ctx):
    law = RateLaw(CALC_ID, v)
    n, s = law.order, law.speed

    def time(x):
        if x >= 1.0:
            return 1.0 / ((1.0 - n) * s) if n < 1.0 else math.inf
        rest = -math.log1p(-x)
        return rest / s if n == 1.0 else math.expm1((n - 1.0) * rest) / ((n - 1.0) * s)

    def best(extra):
        """Conversion at which the slope of the curve equals the mean slope from extra before the start."""
        if extra <= 0.0:
            return 0.0
        return bisect(lambda x: x - s * (1.0 - x) ** n * (time(x) + extra), 0.0, 1.0)

    x = best(v["idle_time"])
    if v["idle_time"] == 0.0 and n > 0.0:
        raise scope_error(CALC_ID, "without idle time the best batch is endlessly short.", "Give idle_time.")
    if n == 0.0:
        x = 1.0
    if x >= 1.0 and n >= 1.0:
        raise scope_error(CALC_ID, "the idle time is far too long for this reaction.", "Check rate and idle_time.")
    out = {
        "time_output": time(x),
        "conversion_output": x,
        "output_highest": law.c0 * x / (time(x) + v["idle_time"]),
    }
    if v["volume"] is not None:
        out["output_flow"] = 60.0 * v["volume"] * out["output_highest"]
    if v["batch_cost_time"] is not None:
        y = 1.0 if n == 0.0 else best(60.0 * v["batch_cost_time"])
        if y >= 1.0 and n >= 1.0:
            raise scope_error(CALC_ID, "the fixed cost is far too high for this reaction.", "Check batch_cost_time.")
        out |= {
            "time_cost": time(y),
            "conversion_cost": y,
            "output_cost": law.c0 * y / (time(y) + v["idle_time"]),
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Best batch time: highest output or lowest cost",
        version="1.0.0",
        summary=(
            "Reaction time and conversion of a batch reactor that give the highest output per time with the idle "
            "time between batches, or the lowest cost per product with the fixed cost of a batch."
        ),
        keywords=(
            "optimum batch time",
            "maximum production rate batch reactor",
            "turnaround time",
            "batch cycle optimization",
            "batch cost optimum",
            "最佳反应时间",
            "批次时间",
            "最大产量",
            "辅助时间",
            "间歇釜优化",
            "最低成本",
        ),
        inputs=(
            ORDER,
            *RATE_CONSTANTS,
            CONCENTRATION,
            nonnegative("idle_time", "Time for filling, heating, emptying and cleaning.", "min", "t_i"),
            positive(
                "batch_cost_time",
                "Cost of one batch that does not depend on the time, over the cost of running per hour, for the lowest cost.",
                "h",
                "θ_c",
                required=False,
            ),
            positive("volume", "Volume of the batch.", "m**3", "V", required=False),
        ),
        outputs=(
            Output("time_output", "Reaction time for the highest output.", "min", "t_1"),
            Output("conversion_output", "Conversion at this time.", "1", "X_1"),
            Output("output_highest", "A converted per volume and time of the whole cycle.", "mol/(L*min)", "p_1"),
            Output("output_flow", "A converted in the reactor per time.", "kmol/h", "F_1"),
            Output("time_cost", "Reaction time for the lowest cost.", "min", "t_2"),
            Output("conversion_cost", "Conversion at this time.", "1", "X_2"),
            Output("output_cost", "A converted per volume and time at the lowest cost.", "mol/(L*min)", "p_2"),
        ),
        formulas=(
            "s = k·C_A0^(n−1) = r_0/C_A0",
            "t = [(1 − X)^(1−n) − 1]/[(n − 1)·s], −ln(1 − X)/s for n = 1",
            "X_1 = s·(1 − X_1)^n·(t_1 + t_i), p_1 = C_A0·X_1/(t_1 + t_i), F_1 = 60·V·p_1",
            "X_2 = s·(1 − X_2)^n·(t_2 + 60·θ_c), p_2 = C_A0·X_2/(t_2 + t_i)",
        ),
        assumptions=(
            "Constant temperature and volume, one reaction. The idle time does not depend on the conversion.",
            (
                "For the lowest cost the raw material left is recovered at no loss, and idle hours count in the fixed "
                "cost of the batch."
            ),
        ),
        limitations=(
            "If unreacted material is lost or the product must be pure, a longer time pays.",
            "With heating and cooling in the batch use the real curve of the conversion.",
        ),
        sources=(
            own(
                "Tangent to the curve of the conversion",
                "The output is highest where the slope of the conversion equals the mean slope over the whole cycle.",
            ),
            RATE_INTEGRAL,
        ),
        related=(
            "mechanical/U-3001",
            "mechanical/U-1007",
        ),
        formula=_formula,
    )
)
