"""mechanical/Z-5406 — accumulation length to cover a stop."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SPACING, one_of, scope_error

CALC_ID = "mechanical/Z-5406"


def _formula(v, ctx):
    full = (v["load_length"] + v["full_gap"]) / 1000.0
    running = 3600.0 * v["speed"] / v["flow"]
    if running <= full * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the loads already stand end to end in normal running.", "Raise the speed.")
    room = 1.0 / full - 1.0 / running
    if one_of(CALC_ID, v, ("stop_time", "length")) == "stop_time":
        stored = v["flow"] * v["stop_time"] / 60.0
        length = stored / room
    else:
        length = v["length"]
        stored = length * room
    out = {
        "buffer_length": length,
        "covered_time": 60.0 * stored / v["flow"],
        "stored_loads": stored,
        "full_loads": length / full,
        "running_loads": length / running,
    }
    if v["clear_flow"] is not None:
        if v["clear_flow"] <= v["flow"]:
            ctx.warn(
                "never_clears", "The next machine is not faster than the flow: the conveyor stays full after a stop."
            )
        else:
            out["clear_time"] = 60.0 * stored / (v["clear_flow"] - v["flow"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Accumulation length to cover a stop",
        version="1.0.0",
        summary="Length of an accumulating conveyor that takes the loads while the next machine stands still, or the stop that a given length covers, and the time to clear it.",
        keywords=(
            "accumulation conveyor",
            "buffer length",
            "machine stop",
            "zero pressure accumulation",
            "downtime cover",
            "积放输送机",
            "缓存",
            "停机时间",
            "缓冲长度",
            "积放辊道",
        ),
        inputs=(
            Param(
                "flow", "Loads per hour that arrive.", unit="1/hour", symbol="q", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "load_length",
                "Length of a load along the conveyor, or of a zone if each zone holds one load.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the conveyor in normal running.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "full_gap",
                "Gap between accumulated loads.",
                unit="mm",
                symbol="s_0",
                required=False,
                default=0.0,
                default_reason="loads touch",
                hard_min=0.0,
            ),
            Param(
                "stop_time",
                "Stop to be covered. Give this or the length.",
                unit="min",
                symbol="t_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length that can accumulate.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clear_flow",
                "Loads per hour that the next machine takes after the stop.",
                unit="1/hour",
                symbol="q_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("buffer_length", "Length of the accumulating conveyor.", "m", "L_b"),
            Output("covered_time", "Stop that it covers.", "min", "t_b"),
            Output("stored_loads", "Loads that arrive during this stop.", "1", "N_s"),
            Output("full_loads", "Loads on the full conveyor.", "1", "N_f"),
            Output("running_loads", "Loads on it in normal running.", "1", "N_r"),
            Output("clear_time", "Time to get back to normal running.", "min", "t_c"),
        ),
        formulas=(
            "p_0 = l + s_0, p = 3600·v/q",
            "N_f = L_b/p_0, N_r = L_b/p, N_s = N_f − N_r = q·t_b/60",
            "t_c = 60·N_s/(q_2 − q)",
        ),
        assumptions=(
            "Loads arrive evenly and close up fully.",
            "The conveyor holds its normal number of loads when the stop begins.",
        ),
        limitations=(
            "Results are means; round the number of loads up and the covered time down.",
            "A second stop before the conveyor is clear is covered only in part.",
        ),
        sources=(SPACING,),
        related=(
            "mechanical/Z-5401",
            "mechanical/Z-5404",
        ),
        formula=_formula,
    )
)
