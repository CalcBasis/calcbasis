"""mechanical/Y-1002 — feed per tooth, feed per turn and feed rate."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, SANDVIK, one_of

CALC_ID = "mechanical/Y-1002"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("feed_per_tooth", "feed_per_turn", "feed_rate"))
    turn = {"feed_per_tooth": v["teeth"], "feed_per_turn": 1.0, "feed_rate": 1.0 / v["spindle_speed"]}[given] * v[given]
    rate = turn * v["spindle_speed"]
    out = {"feed_per_tooth": turn / v["teeth"], "feed_per_turn": turn, "feed_rate": rate}
    if v["path"] is not None:
        out["time"] = v["path"] / rate
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Feed per tooth, feed per turn and feed rate",
        version="1.0.0",
        summary="Converts between feed per tooth, feed per turn and feed rate from the number of teeth and the spindle speed, and gives the time for a feed path.",
        keywords=(
            "feed per tooth",
            "chip load",
            "feed rate",
            "feed per revolution",
            "table feed",
            "每齿进给量",
            "进给速度",
            "每转进给",
            "进给量换算",
        ),
        inputs=(
            Param(
                "teeth",
                "Number of cutting edges that follow each other; 1 for a turning tool, 2 for a twist drill.",
                symbol="z",
                hard_min=1.0,
                whole=True,
                hard_max=1000.0,
            ),
            Param("spindle_speed", "Spindle speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "feed_per_tooth",
                "Feed per tooth. Give one of the three feeds.",
                unit="mm",
                symbol="f_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "feed_per_turn",
                "Feed per turn. Give one of the three feeds.",
                unit="mm",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "feed_rate",
                "Feed rate. Give one of the three feeds.",
                unit="mm/min",
                symbol="v_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "path",
                "Length of the feed path, for the time.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("feed_per_tooth", "Feed per tooth.", "mm", "f_z"),
            Output("feed_per_turn", "Feed per turn.", "mm", "f"),
            Output("feed_rate", "Feed rate.", "mm/min", "v_f"),
            Output("time", "Time for the path.", "min", "t"),
        ),
        formulas=(
            "f = f_z·z",
            "v_f = f_z·z·n",
            "t = L/v_f",
        ),
        assumptions=("All teeth run true and stand at equal angles, so each takes the same feed.",),
        limitations=(
            "The feed rate holds for the centre of the tool. On an inside arc the edge moves faster, on an outside arc slower.",
            "Acceleration of the axes is not included.",
        ),
        sources=(
            SANDVIK,
            MOTION,
        ),
        related=(
            "mechanical/Y-1001",
            "mechanical/Y-1003",
            "mechanical/Y-2101",
        ),
        formula=_formula,
    )
)
