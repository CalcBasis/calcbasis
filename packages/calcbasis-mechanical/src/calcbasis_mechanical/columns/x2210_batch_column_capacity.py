"""mechanical/X-2210 — capacity of a batch column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-2210"


CYCLE = own(
    "Time balance of a batch",
    "Vapour needed for the product over the boil-up, plus the time without product.",
)


def _formula(v, ctx):
    take = v["distillate_share"] * v["charge"]
    vapor = take * (v["mean_reflux"] + 1.0)
    run, side, hours = vapor / v["boil_up"], v["side_time"], v["hours"]
    count = math.floor(hours / (run + side) + 1e-9)
    if count < 1:
        raise scope_error(CALC_ID, "not even one batch fits into the hours.", "Raise the boil-up.")
    out = {
        "distilling_time": run,
        "batch_time": run + side,
        "batches": count,
        "product": count * take,
        "used_share": run / (run + side),
    }
    if side > 0.0:
        out["largest_product"] = math.floor(hours / side + 1e-9) * take
    if v["wanted_product"] is not None:
        need = math.ceil(v["wanted_product"] / take - 1e-9)
        left = hours / need - side
        if left <= 0.0:
            raise scope_error(CALC_ID, "the side times alone fill the year.", "Take a larger charge.")
        out.update(needed_batches=need, needed_boil_up=vapor / left)
    if run < side:
        ctx.warn("side_time", "The column stands longer than it distils: a larger charge pays more than more heat.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Batch column: product per year, batches and boil-up needed",
        version="1.0.0",
        summary=(
            "Yearly product of a batch distillation from charge, boil-up, mean reflux and the time between "
            "batches, the share of the time in which the column works, and the boil-up for a wanted output."
        ),
        keywords=(
            "batch distillation capacity",
            "batches per year column",
            "batch column utilization",
            "boil-up for annual production",
            "间歇精馏 产能",
            "间歇精馏 年产量",
            "批次安排",
            "间歇塔 利用率",
            "每年批次",
        ),
        inputs=(
            positive("charge", "Charge of the still.", "kmol", "W_0"),
            inner_fraction("distillate_share", "Product taken off per batch over the charge.", "d"),
            positive("mean_reflux", "Reflux over distillate, mean over the batch.", "1", "R", hard_max=1000.0),
            positive("boil_up", "Vapour flow of the still.", "kmol/h", "V"),
            Param(
                "side_time",
                "Time per batch for filling, heating up, total reflux, cooling and emptying.",
                unit="h",
                symbol="t_s",
                hard_min=0.0,
            ),
            positive(
                "hours",
                "Hours per year for this product.",
                "h",
                "t_a",
                default=8000.0,
                default_reason="the whole year",
                hard_max=8784.0,
            ),
            positive("wanted_product", "Product wanted per year.", "kmol", "P_w", required=False),
        ),
        outputs=(
            Output("distilling_time", "Time of distillation per batch.", "h", "t_D"),
            Output("batch_time", "Time per batch.", "h", "t_B"),
            Output("batches", "Whole batches per year.", "1", "n_B"),
            Output("product", "Product per year.", "kmol", "P"),
            Output("used_share", "Share of the batch time in which product is made.", "1", "η_t"),
            Output("largest_product", "Product per year with endless boil-up, in whole batches.", "kmol", "P_m"),
            Output("needed_batches", "Batches per year for the wanted product.", "1", "n_w"),
            Output("needed_boil_up", "Boil-up for the wanted product.", "kmol/h", "V_w"),
        ),
        formulas=(
            "t_D = d·W_0·(R + 1)/V",
            "t_B = t_D + t_s, η_t = t_D/t_B",
            "n_B = floor(t_a/t_B), P = n_B·d·W_0",
            "P_m = floor(t_a/t_s)·d·W_0",
            "n_w = ceil[P_w/(d·W_0)]",
            "V_w = d·W_0·(R + 1)/(t_a/n_w − t_s)",
        ),
        assumptions=(
            "The boil-up stays constant and every batch is the same.",
            "No batch is left over from one year to the next.",
        ),
        limitations=(
            ("The mean reflux belongs to the purity and the trays: mechanical/X-2204 and mechanical/X-2205 give it."),
            "Changes of product and cleaning days must be taken off the hours.",
        ),
        sources=(CYCLE,),
        related=(
            "mechanical/X-2204",
            "mechanical/X-2205",
            "mechanical/X-2206",
        ),
        formula=_formula,
    )
)
