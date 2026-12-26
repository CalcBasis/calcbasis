"""mechanical/Y-9004 — overall equipment effectiveness (OEE)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import WORK_TIME, scope_error

CALC_ID = "mechanical/Y-9004"


def _formula(v, ctx):
    planned, running = v["planned_time"], v["planned_time"] - v["stop_time"]
    if running <= 0.0:
        raise scope_error(CALC_ID, "the machine did not run.", "The effectiveness is zero.")
    if v["bad_pieces"] > v["pieces"] or v["pieces"] < 1:
        raise scope_error(CALC_ID, "there are no pieces, or more bad ones than all.", "Check the counts.")
    cycle = v["ideal_cycle"] / 60.0
    ideal, good = cycle * v["pieces"], cycle * (v["pieces"] - v["bad_pieces"])
    if ideal > running * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the pieces need more than the running time.", "The ideal cycle is set too long.")
    return {
        "effectiveness": 100.0 * good / planned,
        "availability": 100.0 * running / planned,
        "performance": 100.0 * ideal / running,
        "quality": 100.0 * good / ideal,
        "stop_loss": v["stop_time"],
        "speed_loss": running - ideal,
        "quality_loss": ideal - good,
        "good_time": good,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Overall equipment effectiveness (OEE)",
        version="1.0.0",
        summary="Availability, performance, quality and overall effectiveness of a machine from planned time, stops, ideal cycle and piece counts, with the time lost in each.",
        keywords=(
            "OEE",
            "overall equipment effectiveness",
            "availability",
            "performance rate",
            "quality rate",
            "设备综合效率",
            "时间开动率",
            "性能开动率",
            "合格率",
        ),
        inputs=(
            Param(
                "planned_time",
                "Planned production time.",
                unit="min",
                symbol="T_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("stop_time", "Stops for breakdown, setup and waiting.", unit="min", symbol="T_s", hard_min=0.0),
            Param(
                "ideal_cycle",
                "Shortest cycle time per piece.",
                unit="s",
                symbol="t_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pieces", "All pieces made.", symbol="N", hard_min=0.0, whole=True),
            Param("bad_pieces", "Pieces scrapped or reworked.", symbol="N_b", hard_min=0.0, whole=True),
        ),
        outputs=(
            Output("effectiveness", "Overall equipment effectiveness.", "percent", "OEE"),
            Output("availability", "Running time over planned time.", "percent", "A"),
            Output("performance", "Ideal time of all pieces over running time.", "percent", "P"),
            Output("quality", "Good over all pieces.", "percent", "Q"),
            Output("stop_loss", "Time lost by stops.", "min", "L_1"),
            Output("speed_loss", "Time lost by slow running and short stops.", "min", "L_2"),
            Output("quality_loss", "Time lost on bad pieces.", "min", "L_3"),
            Output("good_time", "Ideal time of the good pieces.", "min", "T_g"),
        ),
        formulas=(
            "A = (T_p − T_s)/T_p, P = t_i·N/(T_p − T_s), Q = (N − N_b)/N",
            "OEE = A·P·Q = t_i·(N − N_b)/T_p",
        ),
        assumptions=("Breaks and times without orders are not part of the planned time.",),
        limitations=(
            "Values of different plants compare only when planned time and ideal cycle are set by the same rules.",
            "One number hides the cause: look at the three losses.",
        ),
        sources=(WORK_TIME,),
        related=(
            "mechanical/Y-9003",
            "mechanical/Y-9005",
            "mechanical/Y-9203",
        ),
        formula=_formula,
    )
)
