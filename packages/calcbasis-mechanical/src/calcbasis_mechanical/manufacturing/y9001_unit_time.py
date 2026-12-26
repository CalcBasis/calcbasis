"""mechanical/Y-9001 — time per piece with setup and tool changes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_UNIT, WORK_TIME, need

CALC_ID = "mechanical/Y-9001"


def _formula(v, ctx):
    change = 0.0
    if v["tool_change_time"] > 0.0:
        need(CALC_ID, v, ("tool_life",), "a tool change time")
        change = v["tool_change_time"] * v["cutting_time"] / v["tool_life"]
    piece = (v["idle_time"] + v["cutting_time"] + change) * (1.0 + v["allowance"] / 100.0)
    unit = piece + v["setup_time"] / v["batch_size"]
    out = {
        "piece_time": piece,
        "unit_time": unit,
        "batch_time": v["batch_size"] * piece + v["setup_time"],
        "change_time": change,
        "cutting_share": 100.0 * v["cutting_time"] / unit,
    }
    if v["shift_time"] is not None:
        out["pieces_per_shift"] = math.floor(v["shift_time"] / piece + 1e-9)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Time per piece with setup and tool changes",
        version="1.0.0",
        summary="Time per piece from cutting time, handling, tool changes, allowances and the share of the setup, with the time of the batch and the pieces per shift.",
        keywords=(
            "unit time",
            "time per piece",
            "setup time",
            "tool change time",
            "batch time",
            "单件工时",
            "单件时间",
            "准备终结时间",
            "辅助时间",
            "换刀时间",
        ),
        inputs=(
            Param(
                "cutting_time",
                "Cutting time per piece.",
                unit="min",
                symbol="T_C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "idle_time",
                "Loading, unloading, moving and measuring per piece.",
                unit="min",
                symbol="T_i",
                hard_min=0.0,
            ),
            Param(
                "tool_change_time",
                "Time for one tool change.",
                unit="min",
                symbol="T_CT",
                required=False,
                default=0.0,
                default_reason="no tool change",
                hard_min=0.0,
            ),
            Param(
                "tool_life",
                "Cutting time that one edge lasts.",
                unit="min",
                symbol="T_L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowance",
                "Allowance for rest and upkeep on the time above.",
                unit="percent",
                symbol="a_z",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "setup_time",
                "Setup and finish per batch.",
                unit="min",
                symbol="T_s",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "batch_size",
                "Pieces in the batch.",
                symbol="N_b",
                required=False,
                default=1,
                default_reason="single piece",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "shift_time",
                "Working time of a shift.",
                unit="min",
                symbol="T_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("piece_time", "Time per piece without setup.", "min", "T_p"),
            Output("unit_time", "Time per piece with its share of the setup.", "min", "T_u"),
            Output("batch_time", "Time for the batch.", "min", "T_b"),
            Output("change_time", "Tool change time per piece.", "min", "T_w"),
            Output("cutting_share", "Cutting time over time per piece with setup.", "percent", "p_C"),
            Output("pieces_per_shift", "Whole pieces per shift while the batch runs.", "1", "n_d"),
        ),
        formulas=(
            "T_p = (T_i + T_C + T_CT·T_C/T_L)·(1 + a_z)",
            "T_u = T_p + T_s/N_b, T_b = N_b·T_p + T_s",
        ),
        assumptions=(
            "One machine and one worker, operations one after the other.",
            "Tool changes are spread evenly over the pieces.",
        ),
        limitations=(
            "Handling times come from own measurements or a time system.",
            "Scrap, breakdowns and waiting are not included; see the overall equipment effectiveness.",
        ),
        sources=(
            NPTEL_UNIT,
            WORK_TIME,
        ),
        related=(
            "mechanical/Y-1401",
            "mechanical/Y-9005",
            "mechanical/Y-9004",
            "mechanical/Y-9101",
        ),
        formula=_formula,
    )
)
