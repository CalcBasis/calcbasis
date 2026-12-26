"""mechanical/Y-2108 — milling time for faces, slots and contours."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_DRILL_TIME, SHAPE, scope_error

CALC_ID = "mechanical/Y-2108"


def _formula(v, ctx):
    d, width = v["diameter"], v["width_of_cut"]
    if width > d:
        raise scope_error(CALC_ID, "the cut is wider than the cutter.", "Mill the width in several passes.")
    side = v["engagement"] == "side"
    if side:
        run_in = math.sqrt(width * (d - width))
    else:
        run_in = width**2 / (2.0 * (d + math.sqrt((d - width) * (d + width))))
    run_out = 0.0 if v["run_out"] == "end_of_cut" else run_in if side else d - run_in
    travel = v["length"] + run_in + run_out + v["clearance"]
    one = travel / v["feed_rate"]
    return {
        "run_in": run_in,
        "travel": travel,
        "time_per_pass": one,
        "total_time": v["passes"] * (one + v["time_between"]),
        "cutting_share": v["length"] / travel,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Milling time for faces, slots and contours",
        version="1.0.0",
        summary="Time to mill a face, slot or contour from the feed rate, with the exact run-in and run-out of the cutter for side and face milling and with several passes.",
        keywords=(
            "milling time",
            "machining time",
            "cutter approach",
            "overtravel",
            "铣削时间",
            "铣削工时",
            "切入切出长度",
            "走刀时间",
        ),
        inputs=(
            Param(
                "engagement",
                "side: the cutter cuts with its circumference, as in slab milling and contouring. centred: a face mill or slot cutter whose axis runs along the middle of the cut.",
                kind="choice",
                choices=("side", "centred"),
            ),
            Param(
                "length",
                "Length of the surface along the feed.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("diameter", "Diameter of the cutter.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "width_of_cut",
                "Width of cut seen along the axis of the cutter: radial depth for side, width of the face or slot for centred.",
                unit="mm",
                symbol="a_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("feed_rate", "Feed rate.", unit="mm/min", symbol="v_f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "run_out",
                "end_of_cut: the feed stops when the surface is finished. clear: the cutter leaves the work fully.",
                kind="choice",
                choices=("end_of_cut", "clear"),
                required=False,
                default="clear",
                default_reason="safe for the return move",
            ),
            Param(
                "clearance",
                "Extra travel before and after the cut together.",
                unit="mm",
                symbol="c",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "passes",
                "Number of passes: paths side by side times layers.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one pass",
                hard_min=1.0,
                whole=True,
                hard_max=1000000.0,
            ),
            Param(
                "time_between",
                "Time to return and set for each pass.",
                unit="min",
                symbol="t_r",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("run_in", "Travel from the first touch to the full cut.", "mm", "e_1"),
            Output("travel", "Travel of the table for one pass.", "mm", "L_t"),
            Output("time_per_pass", "Cutting time of one pass.", "min", "t_1"),
            Output("total_time", "Time for all passes.", "min", "t"),
            Output("cutting_share", "Share of the travel that is the surface itself.", "1", "η_L"),
        ),
        formulas=(
            "e_1 = √(a_e·(D − a_e)) (side)",
            "e_1 = (D − √(D² − a_e²))/2 (centred)",
            "L_t = L + e_1 + e_2 + c",
            "e_2 = 0 (end of cut), e_1 (clear, side), D − e_1 (clear, centred)",
            "t_1 = L_t/v_f, t = N·(t_1 + t_r)",
        ),
        assumptions=(
            "The feed rate is constant over the whole travel.",
            "A contour is counted by its developed length along the path of the cutter centre.",
        ),
        limitations=(
            "In side milling with more than half the diameter the first touch is not at the surface level; the run-in given is that of the finished surface.",
            "Acceleration at corners is not included; short moves on a machining centre take longer.",
        ),
        sources=(
            NPTEL_DRILL_TIME,
            SHAPE,
        ),
        related=(
            "mechanical/Y-1002",
            "mechanical/Y-2101",
            "mechanical/Y-2002",
        ),
        formula=_formula,
    )
)
