"""mechanical/Y-4002 — runout and the chip of each tooth."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import RUNOUT

CALC_ID = "mechanical/Y-4002"


def _formula(v, ctx):
    z, feed = int(v["teeth"]), v["feed_per_tooth"]
    first = math.radians(v["phase"])
    high = [v["runout"] / 2.0 * math.cos(first + 2.0 * math.pi * i / z) for i in range(z)]
    chips = [max(0.0, min(j * feed + high[i] - high[i - j] for j in range(1, z + 1))) for i in range(z)]
    least = max([0.0] + [(high[i - j] - high[i]) / j for i in range(z) for j in range(1, z)])
    cutting = sum(1 for h in chips if h > 1e-9 * feed)
    if cutting < z:
        ctx.warn(
            "idle_teeth", "Not all teeth cut: the others carry their share, and the surface shows one mark per turn."
        )
    elif max(chips) > 1.5 * feed:
        ctx.warn("uneven_load", "One tooth takes more than half as much again as planned.")
    return {
        "largest_chip": max(chips),
        "smallest_chip": min(chips),
        "load_ratio": max(chips) / feed,
        "cutting_teeth": cutting,
        "largest_step": max(high[i] - high[i - 1] for i in range(z)),
        "feed_for_all": least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Runout and the chip of each tooth",
        version="1.0.0",
        summary="Real chip thickness of each tooth of a cutter that runs out, the thickest and thinnest chip, the number of teeth that still cut, and the feed per tooth at which every tooth cuts.",
        keywords=(
            "runout",
            "chip load",
            "uneven teeth",
            "tool holder runout",
            "milling cutter",
            "跳动",
            "每齿进给",
            "切削厚度不均",
            "刀柄跳动",
        ),
        inputs=(
            Param("teeth", "Teeth of the cutter.", symbol="z", hard_min=1.0, whole=True, hard_max=200.0),
            Param("feed_per_tooth", "Feed per tooth.", unit="mm", symbol="f_z", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "runout",
                "Runout shown by a dial over one turn; twice the eccentricity.",
                unit="mm",
                symbol="e_r",
                hard_min=0.0,
            ),
            Param(
                "phase",
                "Angle from the high side to the first tooth.",
                unit="deg",
                symbol="φ",
                required=False,
                default=0.0,
                default_reason="first tooth on the high side",
                hard_min=0.0,
                hard_max=360.0,
            ),
        ),
        outputs=(
            Output("largest_chip", "Largest chip thickness.", "mm", "h_x"),
            Output("smallest_chip", "Smallest chip thickness.", "mm", "h_n"),
            Output("load_ratio", "Largest over nominal chip thickness.", "1", "q"),
            Output("cutting_teeth", "Teeth that cut.", "1", "z_c"),
            Output("largest_step", "Largest step in radius from one tooth to the next.", "mm", "Δ_r"),
            Output("feed_for_all", "Feed per tooth above which every tooth cuts.", "mm", "f_a"),
        ),
        formulas=(
            "r_i = (e_r/2)·cos(φ + 2·π·i/z)",
            "h_i = min over j = 1 … z of (j·f_z + r_i − r_(i−j)), not below 0",
        ),
        assumptions=(
            "The cutter is exact and only sits off centre.",
            "The chip is taken in the direction of the feed, where it is thickest.",
        ),
        limitations=(
            "Steps between inserts add to the runout.",
            "A slender tool bends away from the high tooth, which evens the load a little.",
        ),
        sources=(RUNOUT,),
        related=(
            "mechanical/Y-2101",
            "mechanical/Y-4001",
            "mechanical/Y-2107",
        ),
        formula=_formula,
    )
)
