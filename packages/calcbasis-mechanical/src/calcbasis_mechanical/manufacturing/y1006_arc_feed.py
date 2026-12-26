"""mechanical/Y-1006 — feed rate on arcs and helices."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TOOL_PATH, scope_error

CALC_ID = "mechanical/Y-1006"


def _formula(v, ctx):
    half = v["tool_diameter"] / 2.0
    radius = v["wall_radius"] - half if v["side"] == "inside" else v["wall_radius"] + half
    if radius <= 1e-9 * half:
        raise scope_error(CALC_ID, "the tool does not fit into the arc.", "Take a tool smaller than the arc.")
    ratio = radius / v["wall_radius"]
    turn = math.hypot(2.0 * math.pi * radius, v["pitch"])
    length = v["arc_angle"] / 360.0 * turn
    if ratio < 0.25:
        ctx.warn("large_contact", "The tool nearly fills the arc: it is in contact over a long arc and may chatter.")
    return {
        "centre_feed": v["edge_feed"] * ratio,
        "feed_ratio": ratio,
        "path_radius": radius,
        "path_length": length,
        "time": 60.0 * length / (v["edge_feed"] * ratio),
        "helix_angle": math.degrees(math.atan(v["pitch"] / (2.0 * math.pi * radius))),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Feed rate on arcs and helices",
        version="1.0.0",
        summary="Feed rate of the tool centre that keeps the wanted feed at the cutting edge on an inside or outside arc, with the length of the path and the time for an arc or a helix.",
        keywords=(
            "circular interpolation",
            "feed correction",
            "tool centre feed",
            "helical interpolation",
            "arc feed",
            "圆弧插补",
            "刀心进给",
            "螺旋插补",
            "进给修正",
        ),
        inputs=(
            Param(
                "side",
                "Tool inside a bore or pocket corner, or outside around a boss.",
                kind="choice",
                choices=("inside", "outside"),
            ),
            Param(
                "wall_radius",
                "Radius of the finished wall.",
                unit="mm",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tool_diameter", "Diameter of the tool.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "edge_feed",
                "Feed rate wanted at the wall.",
                unit="mm/min",
                symbol="v_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "arc_angle",
                "Angle of the arc; 360° for one full turn.",
                unit="deg",
                symbol="φ",
                required=False,
                default=360.0,
                default_reason="a full circle",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pitch",
                "Depth per full turn of a helix.",
                unit="mm",
                symbol="p",
                required=False,
                default=0.0,
                default_reason="a flat arc",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("centre_feed", "Feed rate to program for the tool centre.", "mm/min", "v_c"),
            Output("feed_ratio", "Centre feed over the feed at the wall.", "1", "q"),
            Output("path_radius", "Radius of the path of the centre.", "mm", "R_c"),
            Output("path_length", "Length of the path of the centre.", "mm", "L_c"),
            Output("time", "Time for the path.", "s", "t"),
            Output("helix_angle", "Slope of the path of the centre.", "deg", "β"),
        ),
        formulas=(
            "R_c = R − D/2 (inside), R + D/2 (outside)",
            "v_c = v_f·R_c/R",
            "L_c = φ/360·√((2·π·R_c)² + p²)",
            "tan β = p/(2·π·R_c)",
        ),
        assumptions=(
            "The feed at the wall is taken in the plane of the arc; the slope of a helix is only counted in the length.",
        ),
        limitations=(
            "Some controls correct the feed themselves when cutter compensation is on; do not correct twice.",
            "The larger angle of contact inside an arc raises the force as well.",
        ),
        sources=(TOOL_PATH,),
        related=(
            "mechanical/Y-1002",
            "mechanical/Y-2101",
            "mechanical/Y-2109",
            "mechanical/Y-2307",
        ),
        formula=_formula,
    )
)
