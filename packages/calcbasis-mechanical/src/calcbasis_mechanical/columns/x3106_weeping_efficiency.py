"""mechanical/X-3106 — tray efficiency with weeping."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-3106"


BALANCE = own(
    "Tray balance with liquid that bypasses the contact",
    "Balance of the vapour with the share 1 − w of the liquid, then mixing of both parts, for straight lines.",
)


def _formula(v, ctx):
    e, factor, lost = v["dry_efficiency"] / 100.0, v["stripping_factor"], v["weeping"]
    inner = factor / (1.0 - lost)
    gain = (1.0 - e + e * inner) / (1.0 + lost * e * inner)
    if 1.0 + e * (factor - 1.0) < 1e-6 or gain < 1e-6:
        raise scope_error(CALC_ID, "the vapour would pass the equilibrium on every tray.", "Check E_M and λ.")
    level = abs(factor - 1.0) < 1e-6
    # g − 1 = E·(λ − 1)/(1 + w·E·Λ), written without the difference
    wet = e / (1.0 + lost * e * inner)
    out = {"wet_efficiency": 100.0 * wet, "loss": 100.0 * (1.0 - wet / e), "gain": 1.0 if level else gain}
    if v["trays"] is not None:
        ratio = e / wet if level else math.log1p(e * (factor - 1.0)) / math.log(gain)
        out["trays_needed"] = v["trays"] * ratio
    if lost > 0.2:
        ctx.warn(
            "heavy_weeping", "More than a fifth of the liquid falls through: raise the vapour load or close holes."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tray efficiency with weeping: liquid that falls through the holes unused",
        version="1.0.0",
        summary=(
            "Murphree efficiency that is left when a part of the liquid falls through the holes near the inlet "
            "and misses the contact with the vapour, with the extra trays this needs."
        ),
        keywords=(
            "weeping efficiency",
            "weeping effect tray efficiency",
            "leaking tray",
            "dumping tray",
            "liquid bypass tray",
            "漏液 板效率",
            "漏液 效率 折减",
            "塔板漏液 影响",
            "筛板 漏液 损失",
            "液体短路 塔板",
        ),
        inputs=(
            Param(
                "dry_efficiency",
                "Murphree efficiency of the tray for the vapour without this loss.",
                unit="%",
                symbol="E_M",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=150.0,
            ),
            inner_fraction(
                "weeping", "Liquid that falls through without contact over the liquid that reaches the tray.", "w"
            ),
            positive(
                "stripping_factor",
                "Slope of the equilibrium line times vapour over liquid, m·V/L.",
                "1",
                "λ",
                default=1.0,
                default_reason="mean of a whole column",
                hard_max=20.0,
            ),
            positive("trays", "Trays needed without weeping.", "1", "N_T", required=False, hard_max=1000.0),
        ),
        outputs=(
            Output(
                "wet_efficiency",
                "Murphree efficiency of the tray with weeping, for the liquid that leaves it in all.",
                "%",
                "E_W",
            ),
            Output("loss", "Efficiency lost.", "%", "δ_E"),
            Output("gain", "Factor of the distance from tray to tray.", "1", "g"),
            Output("trays_needed", "Trays needed with weeping.", "1", "N_W"),
        ),
        formulas=(
            "Λ = λ/(1 − w), E = E_M/100",
            "g = (1 − E + E·Λ)/(1 + w·E·Λ)",
            "E_W = 100·(g − 1)/(λ − 1); for λ = 1: E_W = 100·E·(1 − w)/(1 − w + w·E)",
            "δ_E = 100·(1 − E_W/E_M)",
            "N_W = N_T·ln[1 + E·(λ − 1)]/ln g; for λ = 1: N_T·E_M/E_W",
        ),
        assumptions=(
            (
                "The liquid that weeps falls close to the inlet of the tray and takes no part there. It mixes with "
                "the rest before the next tray."
            ),
            "Equilibrium line and operating line are straight, and the liquid that stays on the tray is mixed.",
        ),
        limitations=(
            (
                "This is the worst place for weeping. Liquid that falls near the outlet weir has already met the "
                "vapour and costs little."
            ),
            (
                "The vapour velocity at which weeping starts comes from mechanical/S-4005. The share that weeps must "
                "be measured or estimated."
            ),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/S-4005",
            "mechanical/X-3105",
            "mechanical/X-3107",
            "mechanical/S-4010",
        ),
        formula=_formula,
    )
)
