"""mechanical/Y-2109 — ramping and helical entry of a milling cutter."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TOOL_PATH, many, scope_error

CALC_ID = "mechanical/Y-2109"


def _formula(v, ctx):
    room = v["size"] - v["tool_diameter"]
    if room <= 1e-9 * v["size"]:
        raise scope_error(CALC_ID, "the cutter has no room to move.", "Take a smaller cutter or drill first.")
    travel = room if v["path"] == "slot" else math.pi * room
    step = travel * math.tan(math.radians(v["largest_angle"]))
    if v["depth_limit"] is not None:
        step = min(step, v["depth_limit"])
    passes = many(CALC_ID, v["depth"] / step, "passes")
    each = v["depth"] / passes
    length = passes * math.hypot(travel, each) + travel
    if v["path"] == "helix" and v["size"] > 2.0 * v["tool_diameter"]:
        ctx.warn("core_left", "The bore is wider than two cutters: a core is left in the middle.")
    return {
        "passes": passes,
        "pass_depth": each,
        "ramp_angle": math.degrees(math.atan(each / travel)),
        "travel": travel,
        "path_length": length,
        "time": length / v["feed_rate"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ramping and helical entry of a milling cutter",
        version="1.0.0",
        summary="Depth per pass, number of passes, ramp angle, path length and time to enter solid metal with a cutter along a slot or on a helix, from the largest ramp angle of the cutter.",
        keywords=(
            "ramp angle",
            "helical entry",
            "helical ramping",
            "plunge",
            "slot entry",
            "斜坡下刀",
            "螺旋下刀",
            "下刀角度",
            "坡走铣",
        ),
        inputs=(
            Param(
                "path", "Back and forth along a slot, or a helix in a bore.", kind="choice", choices=("slot", "helix")
            ),
            Param(
                "tool_diameter", "Diameter of the cutter.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "size",
                "Length of the slot from end to end, or diameter of the bore.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("depth", "Depth to reach.", unit="mm", symbol="a", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "largest_angle",
                "Largest ramp angle of the cutter, from its maker.",
                unit="deg",
                symbol="β_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            Param(
                "feed_rate",
                "Feed rate of the tool centre.",
                unit="mm/min",
                symbol="v_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth_limit",
                "Largest depth per pass or turn, from the length of the edges.",
                unit="mm",
                symbol="a_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("passes", "Whole number of passes or turns.", "1", "i"),
            Output("pass_depth", "Depth per pass or turn.", "mm", "a_1"),
            Output("ramp_angle", "Ramp angle used.", "deg", "β"),
            Output("travel", "Level travel of the centre per pass or turn.", "mm", "l"),
            Output("path_length", "Path with the last level pass.", "mm", "l_t"),
            Output("time", "Time.", "min", "t"),
        ),
        formulas=(
            "l = L − D (slot), π·(L − D) (helix)",
            "i = ⌈a/min(l·tan β_m, a_m)⌉",
            "tan β = a/(i·l)",
            "l_t = i·√(l² + a_1²) + l",
        ),
        assumptions=("A last level pass or turn cleans the bottom.",),
        limitations=(
            "The largest ramp angle depends on the cutter; take it from the tool maker.",
            "A cutter that does not cut over its centre also needs a smallest bore, given by its maker.",
        ),
        sources=(TOOL_PATH,),
        related=(
            "mechanical/Y-1006",
            "mechanical/Y-2110",
            "mechanical/Y-2108",
        ),
        formula=_formula,
    )
)
