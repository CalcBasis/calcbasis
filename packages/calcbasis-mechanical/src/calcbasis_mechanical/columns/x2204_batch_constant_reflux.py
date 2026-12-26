"""mechanical/X-2204 — batch distillation at a constant reflux ratio."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._batch import BATCH, BOILUP, CHARGE, STAGES, VOLATILITY, integral, per_charge, still
from ._common import bisect, inner_fraction, one_of, positive, scope_error, value_error

CALC_ID = "mechanical/X-2204"


def _formula(v, ctx):
    a, r, x0 = v["relative_volatility"], v["reflux_ratio"], v["initial_fraction"]
    count, share = round(v["stages"]), r / (r + 1.0)
    name = one_of(CALC_ID, v, "final_fraction", "average_fraction")

    def profile(u):
        """Heavy component of distillate and still, and the change of the latter; u is ln of x_D/(1 − x_D)."""
        top = 1.0 / (1.0 + math.exp(u))
        return top, *still(a, count, share, top, 0.0, -top * (1.0 - top))

    def place(x):
        return bisect(lambda u: 1.0 - x - profile(u)[1], -60.0, 700.0)

    def rate(u):
        top, low, change = profile(u)
        return -change / (low - top)

    def result(u):
        x = 1.0 - profile(u)[1]
        rest = math.exp(-integral(rate, u, start))
        return x, rest, (x0 - rest * x) / (1.0 - rest)

    start = place(x0)
    best = 1.0 - profile(start)[0]
    if name == "final_fraction":
        if v["final_fraction"] > x0 * (1.0 - 1e-6):
            raise value_error(CALC_ID, "the still loses its light component.", "Take final_fraction below the start.")
        end = place(v["final_fraction"])
    else:
        goal = v["average_fraction"]
        if not x0 < goal < best * (1.0 - 1e-9):
            raise scope_error(
                CALC_ID,
                f"the average lies between {x0:.4g} and {best:.6g}, the purity of the first drop.",
                "Take more reflux or more stages for a purer distillate.",
            )
        end = bisect(lambda u: result(u)[2] - goal, -60.0, start - 1e-7, 60)
    x, rest, mean = result(end)
    done = 1.0 - rest
    return {
        "average_distillate": mean,
        "final_still": x,
        "distilled": done,
        "first_distillate": best,
        "last_distillate": 1.0 - profile(end)[0],
        "light_recovery": done * mean / x0,
        **per_charge(v, done, (r + 1.0) * done),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Batch distillation with a column at a constant reflux ratio",
        version="1.0.0",
        summary=(
            "Distillate, residue and vapour of a batch column that runs at one reflux ratio, for two components: "
            "the distillate starts pure and gets poorer, and the average is what counts."
        ),
        keywords=(
            "batch rectification constant reflux",
            "batch distillation column calculation",
            "average distillate composition batch column",
            "batch distillation time",
            "heat demand of batch distillation",
            "Rayleigh equation with column",
            "间歇精馏",
            "恒回流比间歇精馏",
            "间歇精馏时间",
            "间歇精馏馏出液平均组成",
            "间歇精馏塔计算",
            "批次精馏",
        ),
        inputs=(
            VOLATILITY,
            STAGES,
            positive("reflux_ratio", "Reflux ratio, held constant.", "1", "R", hard_max=1e6),
            inner_fraction(
                "initial_fraction", "Mole fraction of the light component in the still at the start.", "x_0"
            ),
            inner_fraction(
                "final_fraction", "Mole fraction of the light component in the still at the end.", "x_1", required=False
            ),
            inner_fraction(
                "average_fraction",
                "Mole fraction of the light component wanted in the whole distillate.",
                "x_m",
                required=False,
            ),
            CHARGE,
            BOILUP,
        ),
        outputs=(
            Output("average_distillate", "Mole fraction of the light component in the whole distillate.", "1", "x_A"),
            Output("final_still", "Mole fraction of the light component in the still at the end.", "1", "x_W"),
            Output("distilled", "Share of the charge that is distilled.", "1", "δ_D"),
            Output("first_distillate", "Mole fraction of the light component in the first distillate.", "1", "x_D0"),
            Output("last_distillate", "Mole fraction of the light component in the last distillate.", "1", "x_D1"),
            Output("light_recovery", "Share of the light component in the distillate.", "1", "φ_1"),
            Output("distillate", "Distillate collected.", "kmol", "D"),
            Output("residue", "Liquid left in the still.", "kmol", "W_1"),
            Output("vapor", "Vapour that the still has to raise.", "kmol", "V"),
            Output("time", "Time of boiling.", "h", "τ"),
        ),
        formulas=(
            "y_1 = x_D, x_n = y_n/[α − (α − 1)·y_n]",
            "y_(n+1) = (R·x_n + x_D)/(R + 1), x_W = x_N",
            "ln(W_0/W_1) = ∫ dx_W/(x_D − x_W) from x_W to x_0",
            "δ_D = 1 − W_1/W_0",
            "x_A = [x_0 − (1 − δ_D)·x_W]/δ_D, φ_1 = δ_D·x_A/x_0",
            "V = (R + 1)·D, D = δ_D·W_0, τ = V/V_b",
        ),
        assumptions=(
            "The liquid held on the trays and in the condenser is small against the charge.",
            "The column has reached its steady profile before the first distillate is drawn.",
            (
                "The relative volatility and the flows in moles are constant over the column; the still is an ideal "
                "stage."
            ),
        ),
        limitations=(
            "With a large hold-up the first cut is less pure, and the real separation is worse.",
            "The time to heat up and to run at total reflux at the start has to be added.",
            "For a distillate of constant purity take mechanical/X-2205.",
        ),
        sources=(BATCH,),
        related=(
            "mechanical/X-2201",
            "mechanical/X-2205",
            "mechanical/X-2012",
            "mechanical/S-4010",
        ),
        formula=_formula,
    )
)
