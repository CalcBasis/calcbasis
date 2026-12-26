"""mechanical/Y-3103 — shot peening coverage and number of passes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import KIRK, many, need, reject_unused, round_area

CALC_ID = "mechanical/Y-3103"


DENTS = ("indent_diameter", "impact_density")


def _formula(v, ctx):
    if v["trial_coverage"] is not None:
        reject_unused(CALC_ID, v, DENTS, "a trial with a measured coverage")
        ratio = -math.log1p(-v["trial_coverage"] / 100.0) / v["trial_passes"]
    else:
        need(CALC_ID, v, DENTS, "the coverage without a trial")
        ratio = v["impact_density"] * round_area(v["indent_diameter"])
    exact = -math.log1p(-v["wanted_coverage"] / 100.0) / ratio
    whole = many(CALC_ID, exact, "passes")
    out = {
        "indent_ratio": ratio,
        "exact_passes": exact,
        "whole_passes": whole,
        "coverage_reached": -100.0 * math.expm1(-whole * ratio),
    }
    if v["passes"] is not None:
        out["coverage_checked"] = -100.0 * math.expm1(-v["passes"] * ratio)
    if v["pass_time"] is not None:
        out["total_time"] = whole * v["pass_time"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shot peening coverage and number of passes",
        version="1.0.0",
        summary="Coverage of a peened surface after any number of passes from the coverage of a trial, or from size and number of the dents, and the passes and time needed for a wanted coverage.",
        keywords=(
            "shot peening",
            "coverage",
            "passes",
            "indent",
            "Avrami",
            "喷丸",
            "覆盖率",
            "喷丸遍数",
            "弹坑",
        ),
        inputs=(
            Param(
                "trial_coverage",
                "Coverage measured after the trial. Give this, or indent_diameter with impact_density.",
                unit="percent",
                symbol="C_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=99.9999,
            ),
            Param(
                "trial_passes",
                "Passes in the trial.",
                symbol="p_1",
                required=False,
                default=1.0,
                default_reason="one pass",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "indent_diameter",
                "Diameter of one dent.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "impact_density",
                "Impacts per area in one pass.",
                unit="1/mm**2",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_coverage",
                "Coverage wanted.",
                unit="percent",
                symbol="C_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=99.9999,
            ),
            Param("passes", "Passes to check.", symbol="p", required=False, hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pass_time",
                "Time of one pass.",
                unit="min",
                symbol="t_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("indent_ratio", "Area of the dents of one pass over the surface.", "1", "A_r"),
            Output("exact_passes", "Passes for the coverage wanted.", "1", "p_w"),
            Output("whole_passes", "Whole passes needed.", "1", "N"),
            Output("coverage_reached", "Coverage after the whole passes.", "percent", "C_N"),
            Output("coverage_checked", "Coverage after the passes to check.", "percent", "C_p"),
            Output("total_time", "Time of the whole passes.", "min", "t"),
        ),
        formulas=(
            "C = 100·(1 − exp(−p·A_r))",
            "A_r = −ln(1 − C_1/100)/p_1 or n·π·d²/4",
            "p_w = −ln(1 − C_w/100)/A_r",
        ),
        assumptions=("The shot hits at random and evenly over the surface, all dents equally large.",),
        limitations=(
            "Full cover is never reached exactly; standards name a coverage that counts as full, often checked by eye.",
            "Coverage says nothing about the depth of the stressed layer; see the intensity in mechanical/Y-3104.",
        ),
        sources=(KIRK,),
        related=(
            "mechanical/Y-3104",
            "mechanical/Y-8207",
        ),
        formula=_formula,
    )
)
