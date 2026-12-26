"""mechanical/Y-2506 — gear shaping time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION

CALC_ID = "mechanical/Y-2506"


def _formula(v, ctx):
    strokes = 1000.0 * v["cutting_speed"] / (2.0 * (v["face_width"] + v["overrun"]))
    enter = v["tooth_depth"] / (v["infeed"] * strokes)
    turn = math.pi * v["module"] * v["teeth"] / (v["rotary_feed"] * strokes)
    time = enter + v["turns"] * turn
    return {
        "strokes": strokes,
        "infeed_time": enter,
        "turn_time": turn,
        "time": time,
        "time_per_gear": time / v["blanks"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gear shaping time",
        version="1.0.0",
        summary="Strokes per minute and time to shape a gear from module, teeth, face width, cutting speed, rotary feed and radial infeed, with roughing and finishing turns.",
        keywords=(
            "gear shaping",
            "shaper cutter",
            "double strokes",
            "rotary feed",
            "infeed",
            "插齿",
            "插齿刀",
            "冲程数",
            "圆周进给",
        ),
        inputs=(
            Param("module", "Transverse module.", unit="mm", symbol="m", hard_min=0.0, hard_min_exclusive=True),
            Param("teeth", "Teeth of the gear.", symbol="z", hard_min=1.0, whole=True),
            Param(
                "face_width",
                "Face width of all blanks together.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("overrun", "Overrun of the stroke at both ends together.", unit="mm", symbol="l_u", hard_min=0.0),
            Param(
                "cutting_speed",
                "Mean cutting speed of the stroke.",
                unit="m/min",
                symbol="v_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rotary_feed",
                "Feed on the pitch circle per double stroke.",
                unit="mm",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "infeed",
                "Radial infeed per double stroke.",
                unit="mm",
                symbol="f_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("tooth_depth", "Depth to feed in.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "turns",
                "Full turns of the gear after the infeed.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="one turn",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "blanks",
                "Gears cut together.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one gear",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("strokes", "Double strokes per minute.", "1/min", "n"),
            Output("infeed_time", "Time to feed in.", "min", "t_r"),
            Output("turn_time", "Time of one turn of the gear.", "min", "t_u"),
            Output("time", "Cutting time.", "min", "t"),
            Output("time_per_gear", "Cutting time per gear.", "min", "t_1"),
        ),
        formulas=(
            "n = 1000·v_c/(2·(b + l_u))",
            "t_r = h/(f_r·n)",
            "t_u = π·m·z/(f_c·n)",
            "t = t_r + i·t_u",
        ),
        assumptions=(
            "The mean speed is the same on the way down and back.",
            "The gear keeps turning while the cutter feeds in, and full turns follow.",
        ),
        limitations=(
            "Loading and the change between roughing and finishing speeds are not included.",
            "Shaving has its own motion and is not covered.",
        ),
        sources=(MOTION,),
        related=(
            "mechanical/Y-2501",
            "mechanical/Y-2505",
            "mechanical/Y-9001",
        ),
        formula=_formula,
    )
)
