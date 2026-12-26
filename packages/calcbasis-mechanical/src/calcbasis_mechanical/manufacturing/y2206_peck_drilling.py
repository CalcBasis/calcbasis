"""mechanical/Y-2206 — cycle time of peck drilling."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, many, scope_error

CALC_ID = "mechanical/Y-2206"


def _formula(v, ctx):
    depth, peck, top, lift = v["depth"], min(v["peck"], v["depth"]), v["clearance"], v["lift"]
    if lift >= peck:
        raise scope_error(CALC_ID, "the lift is as long as a peck.", "Take a shorter lift.")
    pecks = many(CALC_ID, depth / peck, "pecks")
    more = pecks - 1.0
    feed = top + depth + more * lift
    if v["cycle"] == "full_retract":
        rapid = top + depth + more * (2.0 * top - lift) + peck * more * pecks
    else:
        rapid = feed
    time = 60.0 * (feed / v["feed_rate"] + rapid / v["rapid_rate"]) + pecks * v["dwell"]
    plain = 60.0 * (top + depth) * (1.0 / v["feed_rate"] + 1.0 / v["rapid_rate"]) + v["dwell"]
    return {
        "pecks": pecks,
        "hole_time": time,
        "plain_time": plain,
        "extra_time": time - plain,
        "feed_share": 6000.0 * depth / v["feed_rate"] / time,
        "total_time": (v["holes"] * time + (v["holes"] - 1.0) * v["hole_change"]) / 60.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cycle time of peck drilling",
        version="1.0.0",
        summary="Time of a peck drilling cycle with full retract or with chip breaking, the number of pecks, the time lost against drilling in one go, and the time for a pattern of holes.",
        keywords=(
            "peck drilling",
            "deep hole drilling",
            "G83",
            "G73",
            "chip breaking cycle",
            "啄钻",
            "深孔钻",
            "循环时间",
            "断屑",
        ),
        inputs=(
            Param(
                "cycle",
                "Full retract out of the hole each time, or a short lift to break the chip.",
                kind="choice",
                choices=("full_retract", "chip_break"),
            ),
            Param(
                "depth",
                "Depth of the hole with the drill point.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("peck", "Depth of one peck.", unit="mm", symbol="q", hard_min=0.0, hard_min_exclusive=True),
            Param("feed_rate", "Feed rate.", unit="mm/min", symbol="v_f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rapid_rate",
                "Rapid rate along the axis.",
                unit="mm/min",
                symbol="v_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("clearance", "Height of the retract plane over the part.", unit="mm", symbol="R", hard_min=0.0),
            Param(
                "lift",
                "Distance above the last depth where the feed starts again, or the lift to break the chip.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
            ),
            Param(
                "dwell",
                "Stop at the bottom of each peck.",
                unit="s",
                symbol="t_d",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "holes",
                "Number of holes.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one hole",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "hole_change",
                "Time to the next hole.",
                unit="s",
                symbol="t_w",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("pecks", "Number of pecks.", "1", "i"),
            Output("hole_time", "Time per hole.", "s", "t"),
            Output("plain_time", "Time in one go.", "s", "t_0"),
            Output("extra_time", "Time lost by pecking.", "s", "t_x"),
            Output("feed_share", "Share of the time with new metal in the cut.", "percent", "u"),
            Output("total_time", "Time for all holes.", "min", "t_N"),
        ),
        formulas=(
            "i = ⌈l/q⌉",
            "full retract: feed path = R + l + (i − 1)·d, rapid path = R + l + Σ (2·(R + k·q) − d), k = 1 … i − 1",
            "chip break: feed path = R + l + (i − 1)·d, rapid path = R + l + (i − 1)·d",
            "t = s_f/v_f + s_r/v_r + i·t_d",
        ),
        assumptions=(
            "The feed starts at the retract plane.",
            "All pecks but the last have the same depth.",
        ),
        limitations=(
            "Acceleration makes many short rapid moves slower; see mechanical/Y-1007.",
            "Some controls reduce the depth of each peck.",
        ),
        sources=(MOTION,),
        related=(
            "mechanical/Y-2205",
            "mechanical/Y-1007",
            "mechanical/Y-2204",
        ),
        formula=_formula,
    )
)
