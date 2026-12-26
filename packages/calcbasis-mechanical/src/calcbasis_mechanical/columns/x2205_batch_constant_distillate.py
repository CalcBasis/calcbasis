"""mechanical/X-2205 — batch distillation at a constant distillate purity."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._batch import BATCH, BOILUP, CHARGE, STAGES, VOLATILITY, integral, per_charge, still
from ._common import bisect, inner_fraction, scope_error, value_error

CALC_ID = "mechanical/X-2205"


def _formula(v, ctx):
    a, xd, x0, x1 = (v[k] for k in ("relative_volatility", "distillate_fraction", "initial_fraction", "final_fraction"))
    count, top = round(v["stages"]), 1.0 - xd
    if not x1 < x0 < xd:
        raise value_error(
            CALC_ID, "the fractions must fall from distillate to start to end.", "Check the three values."
        )

    def low(share):
        return still(a, count, share, top, 1.0, 0.0)

    if low(0.0)[0] >= 1.0 - x0:
        raise scope_error(CALC_ID, "the first distillate reaches this purity without reflux.", "Ask for a purer one.")
    least = 1.0 - low(1.0)[0]
    if low(1.0 - 1e-6)[0] <= 1.0 - x1:
        raise scope_error(
            CALC_ID,
            f"even at total reflux the still cannot fall below {least:.4g} with this distillate.",
            "Take more stages, a lower purity or an earlier end.",
        )

    # s = ln(R + 1), so that the steep end is spread out
    def place(x):
        return bisect(lambda s: low(-math.expm1(-s))[0] - (1.0 - x), 0.0, 14.0)

    def rate(s):
        heavy, change = low(-math.expm1(-s))
        return change / (heavy - top) ** 2

    first, last = place(x0), place(x1)
    done = (x0 - x1) / (xd - x1)
    vapor = (xd - x0) * integral(rate, first, last)
    if math.expm1(last) > 5.0 * (vapor / done - 1.0):
        ctx.warn("steep_end", "The last reflux is more than five times the mean: an earlier end saves much vapour.")
    return {
        "first_reflux": math.expm1(first),
        "last_reflux": math.expm1(last),
        "mean_reflux": vapor / done - 1.0,
        "least_still": least,
        "distilled": done,
        "light_recovery": done * xd / x0,
        **per_charge(v, done, vapor),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Batch distillation with a rising reflux ratio for a distillate of constant purity",
        version="1.0.0",
        summary=(
            "Reflux ratio at the start and at the end of a batch distillation that keeps the distillate at one "
            "purity, with the amounts, the vapour to be raised and the time, for two components."
        ),
        keywords=(
            "variable reflux batch distillation",
            "constant overhead composition batch",
            "reflux ratio increase during batch",
            "batch distillation vapour demand",
            "batch rectification constant purity",
            "end of batch distillation reflux",
            "恒馏出液组成间歇精馏",
            "变回流比间歇精馏",
            "间歇精馏回流比",
            "间歇精馏蒸气量",
            "塔顶组成恒定",
            "间歇精馏操作时间",
        ),
        inputs=(
            VOLATILITY,
            STAGES,
            inner_fraction(
                "distillate_fraction", "Mole fraction of the light component in the distillate, held constant.", "x_D"
            ),
            inner_fraction(
                "initial_fraction", "Mole fraction of the light component in the still at the start.", "x_0"
            ),
            inner_fraction("final_fraction", "Mole fraction of the light component in the still at the end.", "x_1"),
            CHARGE,
            BOILUP,
        ),
        outputs=(
            Output("first_reflux", "Reflux ratio at the start.", "1", "R_0"),
            Output("last_reflux", "Reflux ratio at the end.", "1", "R_1"),
            Output("mean_reflux", "Constant reflux ratio that would need the same vapour.", "1", "R_m"),
            Output("least_still", "Content of the still that total reflux could reach.", "1", "x_t"),
            Output("distilled", "Share of the charge that is distilled.", "1", "δ_D"),
            Output("light_recovery", "Share of the light component in the distillate.", "1", "φ_1"),
            Output("distillate", "Distillate collected.", "kmol", "D"),
            Output("residue", "Liquid left in the still.", "kmol", "W_1"),
            Output("vapor", "Vapour that the still has to raise.", "kmol", "V"),
            Output("time", "Time of boiling.", "h", "τ"),
        ),
        formulas=(
            "y_1 = x_D, x_n = y_n/[α − (α − 1)·y_n]",
            "y_(n+1) = (R·x_n + x_D)/(R + 1), R so that x_N = x_W",
            "R_0 for x_W = x_0, R_1 for x_W = x_1, x_t for R → ∞",
            "D/W_0 = (x_0 − x_1)/(x_D − x_1), φ_1 = D·x_D/(W_0·x_0)",
            "V = W_0·(x_D − x_0)·∫ (R + 1)/(x_D − x_W)² dx_W from x_1 to x_0",
            "R_m = V/D − 1, τ = V/V_b",
        ),
        assumptions=(
            "The reflux is raised all the time so that the distillate keeps its purity.",
            "The liquid held on the trays and in the condenser is small against the charge.",
            (
                "The relative volatility and the flows in moles are constant over the column; the still is an ideal "
                "stage."
            ),
        ),
        limitations=(
            (
                "Near the end the reflux climbs steeply: stop earlier and take an intermediate cut that goes into the "
                "next batch."
            ),
            "Check that the column does not flood: the boil-up is the same from start to end.",
            "The time to heat up and to run at total reflux at the start has to be added.",
        ),
        sources=(BATCH,),
        related=(
            "mechanical/X-2201",
            "mechanical/X-2204",
            "mechanical/X-2012",
            "mechanical/S-4010",
        ),
        formula=_formula,
    )
)
