"""mechanical/Z-5502 — carrier spacing of an overhead conveyor on slopes and bends."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CARRIERS, scope_error

CALC_ID = "mechanical/Z-5502"


def _formula(v, ctx):
    long, wide, gap = v["load_length"], v["load_width"], v["gap"]
    slope = math.radians(v["slope"])
    level = long + gap
    climb = level / math.cos(slope)
    if slope > 0.0:
        climb = min(climb, (v["load_height"] + gap) / math.sin(slope))  # one load clear above the other
    climb = max(climb, level)
    out = {"level_pitch": level, "slope_pitch": climb}
    pitch = climb
    if v["bend_radius"] is not None:
        radius = v["bend_radius"]
        inner = radius - wide / 2.0
        if inner <= 0.0:
            raise scope_error(CALC_ID, "the load reaches over the centre of the bend.", "Take a larger radius.")
        # inner·sin x - (l/2)·cos x = s/2 as one sine
        reach = math.hypot(inner, long / 2.0)
        if gap / 2.0 >= inner:
            raise scope_error(CALC_ID, "the loads cannot keep this gap in the bend.", "Take a larger radius.")
        half = math.asin(gap / 2.0 / reach) + math.atan2(long / 2.0, inner)
        out["bend_pitch"] = 2.0 * half * radius
        out["outer_radius"] = math.hypot(radius + wide / 2.0, long / 2.0)
        out["inner_radius"] = inner
        pitch = max(pitch, out["bend_pitch"])
    out["least_pitch"] = pitch
    used = pitch
    if v["chain_step"] is not None:
        used = v["chain_step"] * math.ceil(pitch / v["chain_step"] * (1.0 - 1e-12))
        out["used_pitch"] = used
    if v["speed"] is not None:
        out["rate"] = 60000.0 * v["speed"] / used
        if v["wanted_rate"] is not None and out["rate"] < v["wanted_rate"] * (1.0 - 1e-9):
            ctx.warn("too_slow", "The conveyor brings fewer loads per hour than wanted.")
    if v["wanted_rate"] is not None:
        out["needed_speed"] = v["wanted_rate"] * used / 60000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Carrier spacing of an overhead conveyor on slopes and bends",
        version="1.0.0",
        summary="Least spacing of the carriers of an overhead conveyor so that hanging loads keep a gap on the level, on slopes and in horizontal bends, with the swept width in the bend and the loads per hour.",
        keywords=(
            "overhead conveyor",
            "carrier pitch",
            "hanging loads",
            "slope clearance",
            "bend clearance",
            "悬挂输送机",
            "吊具间距",
            "爬坡净空",
            "转弯净空",
            "积放链",
        ),
        inputs=(
            Param(
                "load_length",
                "Length of the load along the track.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_width",
                "Width of the load across the track.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_height",
                "Height of the load with its carrier.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("gap", "Least gap between two loads.", unit="mm", symbol="s", hard_min=0.0),
            Param(
                "slope",
                "Steepest slope of the track.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="level track",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "bend_radius",
                "Smallest radius of a horizontal bend.",
                unit="mm",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chain_step",
                "Distance of the points of the chain where carriers can be hung.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the chain.",
                unit="m/min",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_rate",
                "Loads per hour wanted.",
                unit="1/h",
                symbol="n_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("level_pitch", "Spacing for the level.", "mm", "p_1"),
            Output("slope_pitch", "Spacing along the track for the slope.", "mm", "p_2"),
            Output("bend_pitch", "Spacing along the track for the bend.", "mm", "p_3"),
            Output("least_pitch", "Largest of these.", "mm", "p"),
            Output("used_pitch", "Next larger multiple of the chain step.", "mm", "p_u"),
            Output("outer_radius", "Radius swept by the outer corners in the bend.", "mm", "R_a"),
            Output("inner_radius", "Radius swept by the inner side.", "mm", "R_i"),
            Output("rate", "Loads per hour at this spacing.", "1/h", "n"),
            Output("needed_speed", "Chain speed for the wanted rate.", "m/min", "v_n"),
        ),
        formulas=(
            "p_1 = l + s, p_2 = min((l + s)/cos α, (h + s)/sin α)",
            "p_3 = R·θ, (R − b/2)·sin(θ/2) − (l/2)·cos(θ/2) = s/2",
            "R_a = √((R + b/2)² + l²/4), R_i = R − b/2",
            "n = 60000·v/p_u",
        ),
        assumptions=(
            "Loads are upright boxes hung in their middle, and they do not swing.",
            "In a bend each load stands along the tangent, and the bend is longer than two spacings.",
        ),
        limitations=(
            "Loads swing when the chain starts, stops or jerks: add this to the gap.",
            "In vertical bends between level and slope the loads come closer at the foot or top: check a drawing.",
            "Carriers with two trolleys cut the corner in a bend and need their own check.",
        ),
        sources=(CARRIERS,),
        related=(
            "mechanical/Z-5401",
            "mechanical/Z-5310",
            "mechanical/Z-5111",
        ),
        formula=_formula,
    )
)
