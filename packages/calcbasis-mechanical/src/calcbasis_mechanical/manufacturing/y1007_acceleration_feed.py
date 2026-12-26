"""mechanical/Y-1007 — mean feed on short paths with acceleration."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TOOL_PATH, scope_error

CALC_ID = "mechanical/Y-1007"


def _formula(v, ctx):
    top, first, last = (v[k] / 60.0 for k in ("feed_rate", "entry_feed", "exit_feed"))
    rate, length = 1000.0 * v["acceleration"], v["length"]
    if max(first, last) > top * (1.0 + 1e-12):
        raise scope_error(CALC_ID, "the move starts or ends faster than the programmed feed.", "Lower that feed.")
    if abs(first**2 - last**2) > 2.0 * rate * length * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, "the axes cannot change the speed that much over the move.", "Give a longer move or closer feeds."
        )
    least = (2.0 * top**2 - first**2 - last**2) / (2.0 * rate)
    if length >= least:
        peak, time = top, (2.0 * top - first - last) / rate + (length - least) / top
    else:
        peak = math.sqrt(rate * length + (first**2 + last**2) / 2.0)
        time = (2.0 * peak - first - last) / rate
        ctx.warn(
            "feed_not_reached", "The move is too short to reach the programmed feed; a higher feed changes nothing."
        )
    return {
        "mean_feed": 60.0 * length / time,
        "feed_share": 100.0 * length / time / top,
        "peak_feed": 60.0 * peak,
        "move_time": time,
        "total_time": v["moves"] * time,
        "least_length": least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mean feed on short paths with acceleration",
        version="1.0.0",
        summary="Time and mean feed rate of a straight move with constant acceleration, the highest feed really reached, and the shortest move that reaches the programmed feed.",
        keywords=(
            "acceleration",
            "short moves",
            "real feed rate",
            "machine dynamics",
            "cycle time",
            "加减速",
            "平均进给",
            "实际进给",
            "短刀路",
        ),
        inputs=(
            Param("length", "Length of one move.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "feed_rate", "Programmed feed rate.", unit="mm/min", symbol="v_f", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "acceleration",
                "Acceleration of the axes.",
                unit="m/s**2",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "entry_feed",
                "Feed rate at the start of the move.",
                unit="mm/min",
                symbol="v_1",
                required=False,
                default=0.0,
                default_reason="from rest",
                hard_min=0.0,
            ),
            Param(
                "exit_feed",
                "Feed rate at the end of the move.",
                unit="mm/min",
                symbol="v_2",
                required=False,
                default=0.0,
                default_reason="to rest",
                hard_min=0.0,
            ),
            Param(
                "moves",
                "Number of equal moves.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="one move",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("mean_feed", "Mean feed rate.", "mm/min", "v_m"),
            Output("feed_share", "Mean over programmed feed rate.", "percent", "q"),
            Output("peak_feed", "Highest feed rate reached.", "mm/min", "v_p"),
            Output("move_time", "Time of one move.", "s", "t"),
            Output("total_time", "Time of all moves.", "s", "t_N"),
            Output("least_length", "Shortest move that reaches the programmed feed.", "mm", "L_0"),
        ),
        formulas=(
            "L_0 = (2·v_f² − v_1² − v_2²)/(2·a)",
            "v_p = √(a·L + (v_1² + v_2²)/2) when L < L_0",
            "t = (2·v_p − v_1 − v_2)/a + (L − L_0)/v_f",
        ),
        assumptions=("Constant acceleration, the same for speeding up and slowing down.",),
        limitations=(
            "Jerk limits make the real time longer, most of all on moves of a few millimetres.",
            "The time that the control needs per block is not included.",
        ),
        sources=(TOOL_PATH,),
        related=(
            "mechanical/Y-1002",
            "mechanical/Y-1006",
            "mechanical/Y-2108",
        ),
        formula=_formula,
    )
)
