"""mechanical/Y-2307 — thread milling: path, feed and time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TOOL_PATH, many, scope_error, spindle_speed

CALC_ID = "mechanical/Y-2307"


def _formula(v, ctx):
    size, tool = v["thread_diameter"], v["cutter_diameter"]
    path = size - tool if v["side"] == "inside" else size + tool
    if path <= 1e-9 * size:
        raise scope_error(CALC_ID, "the cutter does not fit into the thread.", "Take a smaller cutter.")
    rows = max(1.0, math.floor(v["row_length"] / v["pitch"] * (1.0 + 1e-9)))
    turns = many(CALC_ID, v["thread_length"] / (rows * v["pitch"]), "turns")
    rpm = spindle_speed(v["cutting_speed"], tool)
    edge = v["feed_per_tooth"] * v["teeth"] * rpm
    centre = edge * path / size
    turn = math.hypot(math.pi * path, v["pitch"])
    return {
        "path_diameter": path,
        "spindle_speed": rpm,
        "edge_feed": edge,
        "centre_feed": centre,
        "turns": turns,
        "time": 60.0 * v["cuts"] * (turns + v["extra_turns"]) * turn / centre,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thread milling: path, feed and time",
        version="1.0.0",
        summary="Helical path, spindle speed, feed of the tool centre, number of turns and time for milling an inside or outside thread with a single-row or a full-form cutter.",
        keywords=(
            "thread milling",
            "helical interpolation",
            "thread mill",
            "centre feed",
            "single row cutter",
            "铣螺纹",
            "螺纹铣刀",
            "螺旋插补",
            "刀心进给",
        ),
        inputs=(
            Param("side", "Inside or outside thread.", kind="choice", choices=("inside", "outside")),
            Param(
                "thread_diameter",
                "Diameter that the tips of the cutter reach: major diameter of an inside thread, minor diameter of an outside thread.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pitch", "Pitch.", unit="mm", symbol="P", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thread_length", "Length of the thread.", unit="mm", symbol="l", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "cutter_diameter",
                "Diameter of the cutter over its tips.",
                unit="mm",
                symbol="D_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "row_length",
                "Length over the rows of teeth; 0 for a single row.",
                unit="mm",
                symbol="l_c",
                required=False,
                default=0.0,
                default_reason="single row",
                hard_min=0.0,
            ),
            Param("teeth", "Teeth around the cutter.", symbol="z", hard_min=1.0, whole=True),
            Param(
                "feed_per_tooth",
                "Feed per tooth at the thread.",
                unit="mm",
                symbol="f_z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "extra_turns",
                "Turns for the arcs in and out.",
                symbol="x",
                required=False,
                default=0.5,
                default_reason="a quarter turn each",
                hard_min=0.0,
            ),
            Param(
                "cuts",
                "Radial cuts.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="one cut",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("path_diameter", "Diameter of the path of the centre.", "mm", "D_p"),
            Output("spindle_speed", "Spindle speed.", "rpm", "n"),
            Output("edge_feed", "Feed rate at the thread.", "mm/min", "v_f"),
            Output("centre_feed", "Feed rate of the centre.", "mm/min", "v_m"),
            Output("turns", "Whole turns of the helix per cut.", "1", "N"),
            Output("time", "Time of the cuts.", "s", "t"),
        ),
        formulas=(
            "D_p = D − D_c (inside), D + D_c (outside)",
            "v_m = f_z·z·n·D_p/D",
            "N = ⌈l/P⌉ for a single row, else ⌈l/(k·P)⌉ with k = whole pitches in l_c",
            "t = i·(N + x)·√((π·D_p)² + P²)/v_m",
        ),
        assumptions=(
            "All rows of the cutter follow each other at whole pitches.",
            "The arcs in and out are as long as the same part of a turn.",
        ),
        limitations=(
            "A cutter close to the size of an inside thread distorts the profile; follow the largest size of its maker.",
            "Approach and retract along the axis are not included.",
        ),
        sources=(TOOL_PATH,),
        related=(
            "mechanical/Y-1006",
            "mechanical/Y-2301",
            "mechanical/Y-2305",
        ),
        formula=_formula,
    )
)
