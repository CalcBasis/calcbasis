"""mechanical/X-2207 — batch column at total reflux in cycles."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-2207"


CYCLES = own(
    "Total reflux with a full drum",
    "Equation of Fenske between drum and still, with the balance of the light component, cycle after cycle.",
)


def _formula(v, ctx):
    power = v["stages"] * math.log(v["relative_volatility"])
    if power > 300.0:
        raise scope_error(CALC_ID, "so many stages give pure products beyond any meaning.", "Take fewer stages.")
    gain, drum = math.exp(power), v["drum"]
    count = int(v["cycles"])
    amount, x = v["charge"], v["charge_fraction"]
    if count * drum >= amount * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "the cycles take more than the charge.", "Use fewer cycles or a smaller drum.")
    tops = []
    for _ in range(count):
        rest, light = amount - drum, amount * x

        def over(s, rest=rest, light=light):
            return drum * gain * s / (1.0 + (gain - 1.0) * s) + rest * s - light

        s = bisect(over, 0.0, x)
        tops.append(gain * s / (1.0 + (gain - 1.0) * s))
        amount, x = rest, s
    mean = sum(tops) / count
    if tops[-1] < 0.9 * tops[0]:
        ctx.warn(
            "falling", "The product gets much poorer from cycle to cycle: stop earlier or keep the last one apart."
        )
    return {
        "first_product": tops[0],
        "last_product": tops[-1],
        "mean_product": mean,
        "still_fraction": x,
        "product": count * drum,
        "light_recovery": count * drum * mean / (v["charge"] * v["charge_fraction"]),
        "total_time": count * (drum / v["boil_up"] + v["settling_time"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Batch distillation at total reflux: product drum emptied in cycles",
        version="1.0.0",
        summary=(
            "Contents of the product drum and the still when a batch column runs at total reflux until it is "
            "steady, the drum is emptied, and this is repeated."
        ),
        keywords=(
            "total reflux batch distillation",
            "cyclic batch distillation",
            "constant total reflux operation",
            "product drum hold-up batch column",
            "全回流 间歇精馏",
            "循环全回流",
            "产品罐 全回流操作",
            "周期性 全回流",
        ),
        inputs=(
            Param(
                "relative_volatility",
                "Relative volatility of the light component, constant.",
                symbol="α",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            positive("stages", "Ideal stages, the still included.", "1", "N", hard_max=200.0),
            positive("charge", "Charge of the still.", "kmol", "W_0"),
            inner_fraction("charge_fraction", "Mole fraction of the light component in the charge.", "z"),
            positive("drum", "Liquid that fills the product drum.", "kmol", "H"),
            Param("cycles", "How often the drum is emptied.", symbol="n_c", whole=True, hard_min=1.0, hard_max=100.0),
            positive("boil_up", "Vapour flow of the still.", "kmol/h", "V"),
            Param(
                "settling_time",
                "Time at total reflux after the drum is full, for each cycle.",
                unit="h",
                symbol="t_e",
                default=1.0,
                default_reason="a value to start with",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("first_product", "Light component in the first product.", "1", "x_1"),
            Output("last_product", "Light component in the last product.", "1", "x_n"),
            Output("mean_product", "Light component in all products together.", "1", "x_m"),
            Output("still_fraction", "Light component left in the still.", "1", "x_W"),
            Output("product", "Product of all cycles.", "kmol", "D"),
            Output("light_recovery", "Part of the light component in the product.", "1", "φ_L"),
            Output("total_time", "Time of all cycles.", "h", "t"),
        ),
        formulas=(
            "x_H/(1 − x_H) = α^N·x_S/(1 − x_S) at the end of each cycle",
            "W·x = H·x_H + (W − H)·x_S: still before the cycle, drum and still after it",
            "next cycle: W becomes W − H, x becomes x_S",
            "x_m = Σ H·x_H/(n_c·H), D = n_c·H",
            "φ_L = D·x_m/(W_0·z)",
            "t = n_c·(H/V + t_e)",
        ),
        assumptions=(
            "Constant relative volatility; the column reaches its steady state in every cycle.",
            "No liquid is held on the trays or in the packing.",
        ),
        limitations=(
            (
                "Good for a small amount of light component and high purity, because nothing has to be controlled but "
                "the level."
            ),
            "The drum must be mixed. Liquid on the trays lowers the purity of the first product.",
            "The time to settle has to be measured: it grows with the drum and the purity.",
        ),
        sources=(CYCLES,),
        related=(
            "mechanical/X-2204",
            "mechanical/X-2205",
            "mechanical/X-2210",
            "mechanical/X-7206",
        ),
        formula=_formula,
    )
)
