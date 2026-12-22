"""mechanical/M-4019 — numbers of teeth that come closest to a wanted ratio."""

from __future__ import annotations

import math
from bisect import bisect_left

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole

CALC_ID = "mechanical/M-4019"

SEARCH = Source(
    title="Search over all numbers of teeth",
    license_status="own_derivation",
    note="Every pair of numbers of teeth within the limits is tried. For two stages each first stage is combined with the second "
    "stages next to the ratio that is left, so no better combination is missed.",
)


def _pairs(low: int, high: int, total: int | None, coprime: bool) -> list[tuple[float, int, int]]:
    """(ratio, pinion, gear) for each different ratio ≥ 1, with the smallest numbers of teeth, sorted by ratio."""
    best: dict[tuple[int, int], tuple[int, int]] = {}
    for pinion in range(low, high + 1):
        gears = range(pinion, high + 1) if total is None else (total - pinion,)
        for gear in gears:
            if not pinion <= gear <= high:
                continue
            common = math.gcd(pinion, gear)
            if coprime and common > 1:
                continue
            best.setdefault((gear // common, pinion // common), (pinion, gear))
    return sorted((gear / pinion, pinion, gear) for pinion, gear in best.values())


def _rank(error: float, target: float, teeth: int) -> tuple[float, int]:
    return round(abs(error) / target, 12), teeth


def _formula(v, ctx):
    target = v["ratio"]
    stages = 2 if v["stages"] == "two" else 1
    low = whole(CALC_ID, v["least_teeth"], "the least number of teeth", 1)
    high = whole(CALC_ID, v["most_teeth"], "the largest number of teeth", low)
    total = v["teeth_sum"]
    if total is not None:
        if stages == 2:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: a sum of teeth is only used for one stage.",
                hint="Leave teeth_sum out, or choose one stage.",
            )
        total = whole(CALC_ID, total, "the sum of teeth", 2 * low)
    pairs = _pairs(low, high, total, v["hunting_tooth"] == "yes")
    if not pairs:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no pair of gears meets the limits on the numbers of teeth.",
            hint="Widen least_teeth and most_teeth, or change teeth_sum.",
        )
    if stages == 1:
        ratio, *teeth = min(pairs, key=lambda p: _rank(p[0] - target, target, p[1] + p[2]))
    else:
        ratios = [p[0] for p in pairs]
        best = None
        for first in pairs:
            at = bisect_left(ratios, target / first[0] * (1.0 - 1e-13))
            for second in pairs[max(at - 1, 0) : at + 1]:
                if second[0] > first[0]:
                    continue
                teeth = [*first[1:], *second[1:]]
                exact = teeth[1] * teeth[3] / (teeth[0] * teeth[2])
                key = _rank(exact - target, target, sum(teeth))
                if best is None or key < best[0]:
                    best = key, exact, teeth
        _, ratio, teeth = best
    deviation = 100.0 * (ratio / target - 1.0)
    if abs(deviation) > v["tolerance"]:
        ctx.warn(
            "ratio_out_of_tolerance",
            f"The closest ratio is {ratio:.6g}, {deviation:+.3g} % from the wanted one and outside ±{v['tolerance']:g} %. Allow "
            "more teeth or another stage.",
        )
    result = {
        "ratio_result": ratio,
        "deviation": deviation,
        "teeth_1": teeth[0],
        "teeth_2": teeth[1],
        "teeth_total": sum(teeth),
    }
    if stages == 2:
        result |= {"teeth_3": teeth[2], "teeth_4": teeth[3], "ratio_first_stage": teeth[1] / teeth[0]}
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Gear ratio: matching numbers of teeth",
        version="1.0.0",
        summary=(
            "Finds the numbers of teeth of one or two gear stages that come closest to a wanted ratio within limits on the numbers "
            "of teeth, optionally for a fixed sum of teeth or without common divisors."
        ),
        keywords=(
            "gear ratio",
            "number of teeth",
            "gear tooth combination",
            "change gears",
            "two-stage gearbox ratio",
            "approximate ratio",
            "传动比",
            "齿数配凑",
            "配齿",
            "挂轮",
            "两级传动",
        ),
        inputs=(
            Param(
                "ratio",
                "Wanted ratio: speed of the driving gear over speed of the driven gear, at least 1. For a step-up drive give the "
                "reciprocal and swap the gears.",
                unit="1",
                symbol="i",
                hard_min=1.0,
                hard_max=10000.0,
            ),
            Param(
                "stages",
                "Number of gear stages.",
                kind="choice",
                choices=("one", "two"),
                default="one",
                default_reason="simple gear pair",
            ),
            positive(
                "least_teeth",
                "Least number of teeth of a gear.",
                None,
                "z_min",
                required=False,
                default=17.0,
                default_reason="spur gears without undercut in practice",
                hard_max=200.0,
            ),
            positive(
                "most_teeth",
                "Largest number of teeth of a gear.",
                None,
                "z_max",
                required=False,
                default=120.0,
                default_reason="common range of gear cutters",
                hard_max=200.0,
            ),
            positive(
                "teeth_sum",
                "One stage only: sum of the numbers of teeth, for a fixed centre distance; 2·a·cos β/m_n.",
                None,
                "z_Σ",
                required=False,
            ),
            Param(
                "hunting_tooth",
                "yes: the numbers of teeth of a stage have no common divisor, so every tooth meets every tooth of the other gear.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no restriction",
            ),
            Param(
                "tolerance",
                "Deviation above which a warning is given.",
                unit="percent",
                symbol="δ_max",
                default=1.0,
                default_reason="choice of this calculation",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("ratio_result", "Ratio of the gears found.", "1", "i_x"),
            Output("deviation", "Deviation from the wanted ratio.", "percent", "δ"),
            Output("teeth_1", "Teeth of the driving gear of the first stage.", "1", "z_1"),
            Output("teeth_2", "Teeth of the driven gear of the first stage.", "1", "z_2"),
            Output("teeth_3", "Teeth of the driving gear of the second stage.", "1", "z_3"),
            Output("teeth_4", "Teeth of the driven gear of the second stage.", "1", "z_4"),
            Output("ratio_first_stage", "Ratio of the first stage.", "1", "i_1"),
            Output("teeth_total", "Sum of all teeth.", "1", "Σz"),
        ),
        formulas=(
            "i_x = z_2/z_1; two stages: i_x = (z_2/z_1)·(z_4/z_3)",
            "δ = i_x/i − 1, |δ| → min for z_min ≤ z ≤ z_max",
        ),
        assumptions=(
            "Of combinations that are equally close, the one with the fewest teeth is returned.",
            "With two stages the first one has the larger ratio.",
        ),
        limitations=(
            "Strength, equal centre distances of the two stages and space for the shafts are not considered.",
            "Only external gear pairs with ratios of at least 1 in each stage are searched.",
        ),
        sources=(SEARCH,),
        related=("mechanical/M-4005", "mechanical/M-4412", "mechanical/M-4008", "mechanical/M-4701"),
        formula=_formula,
    )
)
