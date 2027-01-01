"""mechanical/Y-2306 — speed and helix angle in thread turning."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HELIX, MOTION, scope_error, spindle_speed, surface_speed

CALC_ID = "mechanical/Y-2306"


def _formula(v, ctx):
    middle = v["pitch_diameter"]
    if middle is None:
        middle = v["diameter"] - 3.0 * math.sqrt(3.0) / 8.0 * v["pitch"]
    if not 0.0 < middle <= v["diameter"]:
        raise scope_error(CALC_ID, "the pitch diameter does not fit the thread.", "Check diameter and pitch.")
    lead = v["starts"] * v["pitch"]
    helix = math.degrees(math.atan(lead / (math.pi * middle)))
    rpm = spindle_speed(v["cutting_speed"], v["diameter"])
    if v["highest_feed"] is not None and rpm * lead > v["highest_feed"] * (1.0 + 1e-9):
        rpm = v["highest_feed"] / lead
        ctx.warn("feed_limited", "The highest feed of the axis limits the spindle speed.")
    out = {
        "helix_angle": helix,
        "lead": lead,
        "spindle_speed": rpm,
        "feed_rate": rpm * lead,
        "used_speed": surface_speed(rpm, v["diameter"]),
    }
    if v["side_clearance"] > 0.0:
        left = (v["side_clearance"] + v["tilt"] - helix, v["side_clearance"] - v["tilt"] + helix)
        out["leading_clearance"], out["trailing_clearance"] = left
        if min(left) <= 0.0:
            ctx.warn("flank_rubs", "One flank of the tool rubs: tilt the tool or take another shim.")
    if v["acceleration"] is not None:
        out["run_in"] = (rpm * lead / 60.0) ** 2 / (2000.0 * v["acceleration"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Speed and helix angle in thread turning",
        version="1.0.0",
        summary="Spindle speed, feed rate and helix angle for turning a thread, with the limit by the highest feed of the machine, the clearance left on both flanks of the tool, and the run-in distance.",
        keywords=(
            "thread turning",
            "helix angle",
            "shim angle",
            "threading speed",
            "run-in distance",
            "车螺纹",
            "螺旋升角",
            "刀垫",
            "螺纹转速",
            "升速段",
        ),
        inputs=(
            Param(
                "diameter",
                "Major diameter of the thread.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
                thread_pitch_input="pitch",
            ),
            Param("pitch", "Pitch.", unit="mm", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "starts",
                "Number of starts.",
                symbol="z",
                required=False,
                default=1.0,
                default_reason="single start",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "pitch_diameter",
                "Pitch diameter; from the ISO profile if left out.",
                unit="mm",
                symbol="d_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cutting_speed",
                "Cutting speed wanted.",
                unit="m/min",
                symbol="v_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "highest_feed",
                "Highest feed rate of the axis.",
                unit="mm/min",
                symbol="v_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_clearance",
                "Clearance angle of the tool on both flanks, before tilting.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="not checked",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "tilt",
                "Tilt of the tool or the shim in the direction of the helix.",
                unit="deg",
                symbol="λ",
                required=False,
                default=0.0,
                default_reason="not tilted",
                hard_max=45.0,
                hard_min=-45.0,
            ),
            Param(
                "acceleration",
                "Acceleration of the axis, for the run-in.",
                unit="m/s**2",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("helix_angle", "Helix angle at the pitch diameter; the tilt wanted.", "deg", "ψ"),
            Output("lead", "Lead.", "mm", "P_h"),
            Output("spindle_speed", "Spindle speed.", "rpm", "n"),
            Output("feed_rate", "Feed rate of the axis.", "mm/min", "v_f"),
            Output("used_speed", "Cutting speed that results.", "m/min", "v_r"),
            Output("leading_clearance", "Clearance left on the leading flank.", "deg", "α_1"),
            Output("trailing_clearance", "Clearance left on the trailing flank.", "deg", "α_2"),
            Output("run_in", "Distance to reach the feed.", "mm", "l_a"),
        ),
        formulas=(
            "P_h = z·P",
            "tan ψ = P_h/(π·d_2)",
            "d_2 = d − 3·√3/8·P (ISO profile)",
            "n = 1000·v_c/(π·d), at most v_x/P_h",
            "α_1 = α + λ − ψ, α_2 = α − λ + ψ",
            "l_a = v_f²/(2·a)",
        ),
        assumptions=("Without a pitch diameter the basic ISO metric profile is used.",),
        limitations=(
            "The clearances on the flanks are taken in the plane of the helix; the helix is steeper at the minor diameter.",
            "The control needs extra distance to synchronise; follow its manual.",
        ),
        sources=(
            HELIX,
            MOTION,
        ),
        related=(
            "mechanical/Y-2305",
            "mechanical/Y-2310",
            "mechanical/Y-1001",
        ),
        formula=_formula,
    )
)
