"""mechanical/X-2201 — simple batch distillation without a column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._batch import BOILUP, CHARGE, VOLATILITY, per_charge
from ._common import bisect, inner_fraction, one_of, own, scope_error, value_error
from ._stages import vapor

CALC_ID = "mechanical/X-2201"


RAYLEIGH = own(
    "Balance of a simple still",
    "Derived from d(W·x) = y·dW with a constant relative volatility; the result is known as the Rayleigh equation.",
)


def _formula(v, ctx):
    a, x0 = v["relative_volatility"], v["initial_fraction"]
    name = one_of(CALC_ID, v, "final_fraction", "distilled_share", "average_fraction")

    def left(x):
        return math.exp((math.log(x / x0) + a * math.log((1.0 - x0) / (1.0 - x))) / (a - 1.0))

    def average(x):
        rest = left(x)
        return (x0 - rest * x) / (1.0 - rest)

    if name == "final_fraction":
        x = v["final_fraction"]
        if x >= x0:
            raise value_error(CALC_ID, "the still loses its light component.", "Take final_fraction below the start.")
    elif name == "distilled_share":
        x = bisect(lambda x: left(x) - (1.0 - v["distilled_share"]), x0 * 1e-300, x0)
    else:
        goal = v["average_fraction"]
        if not x0 < goal < vapor(a, x0):
            raise scope_error(
                CALC_ID,
                f"the average lies between {x0:.4g} at the end and {vapor(a, x0):.4g} for the first drop.",
                "Use a column for a purer distillate.",
            )
        x = bisect(lambda x: average(x) - goal, x0 * 1e-300, x0 * (1.0 - 1e-9))
    share = 1.0 - left(x)
    if share < 1e-9:
        raise scope_error(CALC_ID, "almost nothing is distilled.", "Take an end that lies farther from the start.")
    mean = (x0 - (1.0 - share) * x) / share
    return {
        "final_still": x,
        "distilled": share,
        "average_distillate": mean,
        "first_vapor": vapor(a, x0),
        "last_vapor": vapor(a, x),
        "light_recovery": share * mean / x0,
        **{k: w for k, w in per_charge(v, share, share).items() if k != "vapor"},
    }


register(
    Calculation(
        id=CALC_ID,
        name="Simple batch distillation: composition and amount from the Rayleigh equation",
        version="1.0.0",
        summary=(
            "Distillate and residue of a still without a column for two components: how the content of the still "
            "falls as liquid is boiled off, and how pure the collected distillate is."
        ),
        keywords=(
            "Rayleigh equation distillation",
            "simple distillation calculation",
            "differential distillation",
            "batch still without column",
            "average distillate composition",
            "boil off light component from a tank",
            "瑞利方程",
            "简单蒸馏",
            "微分蒸馏",
            "间歇蒸馏釜残液组成",
            "馏出液平均组成",
            "蒸出多少",
        ),
        inputs=(
            VOLATILITY,
            inner_fraction(
                "initial_fraction", "Mole fraction of the light component in the still at the start.", "x_0"
            ),
            inner_fraction(
                "final_fraction", "Mole fraction of the light component in the still at the end.", "x_1", required=False
            ),
            inner_fraction("distilled_share", "Share of the moles that is boiled off.", "δ", required=False),
            inner_fraction(
                "average_fraction",
                "Mole fraction of the light component in the whole distillate.",
                "x_m",
                required=False,
            ),
            CHARGE,
            BOILUP,
        ),
        outputs=(
            Output("final_still", "Mole fraction of the light component in the still at the end.", "1", "x_W"),
            Output("distilled", "Share of the moles that is boiled off.", "1", "δ_D"),
            Output("average_distillate", "Mole fraction of the light component in the whole distillate.", "1", "x_D"),
            Output("first_vapor", "Mole fraction of the light component in the first distillate.", "1", "y_0"),
            Output("last_vapor", "Mole fraction of the light component in the last distillate.", "1", "y_1"),
            Output("light_recovery", "Share of the light component that is boiled off.", "1", "φ_1"),
            Output("distillate", "Distillate collected.", "kmol", "D"),
            Output("residue", "Liquid left in the still.", "kmol", "W_1"),
            Output("time", "Time of boiling.", "h", "τ"),
        ),
        formulas=(
            "ln(W_1/W_0) = {ln(x_W/x_0) + α·ln[(1 − x_0)/(1 − x_W)]}/(α − 1)",
            "δ_D = 1 − W_1/W_0",
            "x_D = [x_0 − (1 − δ_D)·x_W]/δ_D",
            "y = α·x/[1 + (α − 1)·x] for y_0 at x_0 and y_1 at x_W",
            "φ_1 = δ_D·x_D/x_0",
            "D = δ_D·W_0, τ = D/V_b",
        ),
        assumptions=(
            "The vapour leaves in equilibrium with the well mixed liquid and is condensed completely.",
            "No reflux, also none from condensation on the wall of the still.",
            "The relative volatility is constant over the range.",
        ),
        limitations=(
            "For a mixture far from ideal divide the range into steps, each with its own volatility.",
            "With a column above the still take mechanical/X-2204.",
        ),
        sources=(RAYLEIGH,),
        related=(
            "mechanical/X-2204",
            "mechanical/X-2205",
            "mechanical/X-2211",
            "mechanical/X-1203",
        ),
        formula=_formula,
    )
)
