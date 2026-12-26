"""mechanical/Y-2305 — thread turning: number of passes and infeed with equal chip area."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHAPE, need, one_of, scope_error, whole_up

CALC_ID = "mechanical/Y-2305"


def _formula(v, ctx):
    depth = v["thread_depth"]
    if one_of(CALC_ID, v, ("passes", "first_infeed")) == "passes":
        n = round(v["passes"])
    else:
        n = whole_up(min(1.0e6, (depth / v["first_infeed"]) ** 2))
        if n > 1000:
            raise scope_error(CALC_ID, "this needs more than 1000 passes.", "Take a deeper first pass.")
    i = round(v["pass_number"])
    if i > n:
        if n > 1:
            raise scope_error(CALC_ID, f"there are only {n} passes.", "Ask for an earlier pass.")
        i = 1
    out = {
        "passes": n,
        "first_infeed": depth / math.sqrt(n),
        "depth_after_pass": depth * math.sqrt(i / n),
        "infeed": depth / math.sqrt(n) / (math.sqrt(i) + math.sqrt(i - 1)),
        "last_infeed": depth / math.sqrt(n) / (math.sqrt(n) + math.sqrt(n - 1)),
        "area_per_pass": depth**2 * math.tan(math.radians(v["thread_angle"] / 2.0)) / n,
    }
    timing = ("length", "lead", "spindle_speed")
    if any(v[x] is not None for x in timing):
        need(CALC_ID, v, timing, "the time")
        one = v["length"] / (v["lead"] * v["spindle_speed"])
        out["time"] = (n + v["spring_passes"]) * (one + v["return_time"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thread turning: number of passes and infeed with equal chip area",
        version="1.0.0",
        summary="Infeed of each pass of a turned thread so that every pass removes the same area, the number of passes for a given first depth, and the cutting time.",
        keywords=(
            "thread turning",
            "threading passes",
            "infeed",
            "single point threading",
            "车螺纹",
            "走刀次数",
            "进刀量",
            "等面积切削",
        ),
        inputs=(
            Param(
                "thread_depth",
                "Depth of the thread, on the radius.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "passes",
                "Number of cutting passes. Give this or first_infeed.",
                symbol="N",
                required=False,
                hard_min=1.0,
                whole=True,
                hard_max=1000.0,
            ),
            Param(
                "first_infeed",
                "Largest depth of the first pass, on the radius. Give this or passes.",
                unit="mm",
                symbol="a_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pass_number",
                "Pass for which the infeed is wanted.",
                symbol="i",
                required=False,
                default=2.0,
                default_reason="second pass",
                hard_min=1.0,
                whole=True,
                hard_max=1000.0,
            ),
            Param(
                "thread_angle",
                "Angle between the flanks.",
                unit="deg",
                symbol="α",
                required=False,
                default=60.0,
                default_reason="ISO metric and unified threads",
                hard_max=120.0,
                hard_min=10.0,
            ),
            Param(
                "spring_passes",
                "Passes without infeed at the end.",
                symbol="N_s",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=100.0,
                whole=True,
            ),
            Param(
                "length",
                "Length of the thread with run-in and run-out.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lead",
                "Lead: travel per turn.",
                unit="mm",
                symbol="P_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spindle_speed",
                "Spindle speed.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "return_time",
                "Time to go back after each pass.",
                unit="min",
                symbol="t_r",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("passes", "Number of cutting passes.", "1", "N"),
            Output("first_infeed", "Depth of the first pass.", "mm", "a_1"),
            Output("depth_after_pass", "Depth reached after the pass asked for.", "mm", "h_i"),
            Output("infeed", "Infeed of the pass asked for.", "mm", "a_i"),
            Output("last_infeed", "Infeed of the last cutting pass.", "mm", "a_N"),
            Output("area_per_pass", "Area cut in each pass.", "mm**2", "A_p"),
            Output("time", "Time for the thread.", "min", "t"),
        ),
        formulas=(
            "N = ⌈(h/a_1)²⌉, a_1 = h/√N",
            "h_i = h·√(i/N), a_i = h_i − h_(i−1)",
            "A_p = h²·tan(α/2)/N",
            "t = (N + N_s)·(L/(P_h·n) + t_r)",
        ),
        assumptions=(
            "The tool is a sharp V, so that the area grows with the square of the depth.",
            "The tool is fed in square to the axis or along a flank; the area is the same.",
        ),
        limitations=(
            "The nose radius makes the first passes larger than calculated; tool makers often lower the first pass for this reason.",
            "The last infeed must stay above the least chip thickness of the tool, or it rubs.",
            "The number of passes for a material comes from the tool maker.",
        ),
        sources=(SHAPE,),
        related=(
            "mechanical/B-01",
            "mechanical/Y-2301",
            "mechanical/Y-2002",
        ),
        formula=_formula,
    )
)
