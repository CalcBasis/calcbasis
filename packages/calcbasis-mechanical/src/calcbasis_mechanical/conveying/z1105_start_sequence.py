"""mechanical/Z-1105 — start and stop sequence of conveyors in series."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BELT_START, SEQUENCE

CALC_ID = "mechanical/Z-1105"


def _formula(v, ctx):
    rows, flow = v["conveyors"], v["mass_flow"] / 3.6  # kg/s
    if any(r["speed"] <= 0.0 for r in rows):
        raise CalcError("invalid_value", f"{CALC_ID}: a belt has no speed.", hint="Give a speed above zero.")
    clear = sum(r["length"] / r["speed"] for r in rows)
    extra = [flow * (a["stop_time"] - b["stop_time"]) / 2.0 for a, b in zip(rows, rows[1:], strict=False)]
    most = max(extra)
    out = {
        "start_time": sum(r["start_time"] for r in rows) + (len(rows) - 1) * v["start_delay"],
        "clear_time": clear,
        "running_mass": flow * clear / 1000.0,
        "worst_transfer": float(extra.index(most) + 1) if most > 0.0 else 0.0,
        "surplus": max(0.0, most),
        "total_surplus": sum(x for x in extra if x > 0.0),
    }
    if v["room"] is not None and most > 0.0:
        out["longest_stop_ahead"] = rows[extra.index(most) + 1]["stop_time"] + 2.0 * v["room"] / flow
        if most > v["room"] * (1.0 + 1e-9):
            ctx.warn(
                "transfer_blocks",
                "The transfer cannot hold the surplus: brake the belt before it, or let the next one coast.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Start and stop sequence of conveyors in series",
        version="1.0.0",
        summary="Time to start a line of belts from its far end, time to run it empty, and the material that piles up at each transfer when all belts stop at once and a belt coasts longer than the next one.",
        keywords=(
            "start sequence",
            "interlock",
            "cascade start",
            "transfer point blockage",
            "coasting time",
            "emergency stop",
            "起动顺序",
            "逆流起动",
            "顺流停机",
            "联锁",
            "转载点堵料",
            "急停",
        ),
        inputs=(
            Param(
                "conveyors",
                "Conveyors in the direction of flow, the first one is fed.",
                kind="table",
                fields=(*BELT_START,),
                min_rows=2,
                max_rows=30,
            ),
            Param(
                "mass_flow",
                "Flow on the line when it stops.",
                unit="t/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_delay",
                "Pause after a belt has reached its speed until the one before it starts.",
                unit="s",
                symbol="t_d",
                required=False,
                default=0.0,
                default_reason="no pause",
                hard_min=0.0,
            ),
            Param(
                "room", "Mass that each transfer point can hold.", unit="kg", symbol="m_r", required=False, hard_min=0.0
            ),
        ),
        outputs=(
            Output("start_time", "Time until the first belt runs and can be fed.", "s", "t_start"),
            Output("clear_time", "Time to run the line empty after the feed has stopped.", "s", "t_clear"),
            Output("running_mass", "Material on all belts.", "t", "m_L"),
            Output(
                "worst_transfer",
                "Transfer with the largest surplus: behind the belt of this row; 0 if there is none.",
                "1",
                "k_w",
            ),
            Output("surplus", "Largest surplus at one transfer when all belts stop at once.", "kg", "m_s"),
            Output("total_surplus", "Sum of the surplus at all transfers.", "kg", "m_sum"),
            Output(
                "longest_stop_ahead",
                "Longest stopping time the belt before the worst transfer may have, so that the room is enough.",
                "s",
                "t_max",
            ),
        ),
        formulas=(
            "t_start = Σ_i t_ai + (n − 1)·t_d, t_clear = Σ_i L_i/v_i",
            "m_s = max_i [Q·(t_si − t_s(i+1))/7.2]",
            "t_max = t_s(k+1) + 7.2·m_r/Q",
        ),
        assumptions=(
            "Speed falls and rises evenly with time.",
            "All belts carry the same flow in tonnes per hour when they stop.",
            "A normal stop lets each belt run empty before it stops, so nothing piles up.",
        ),
        limitations=(
            "What a belt that still runs after its feeder has stopped carries away is not counted against surplus elsewhere.",
            "If one belt trips alone, the belt before it must be stopped by the interlock: enter the reaction time as part of its stopping time.",
        ),
        sources=(SEQUENCE,),
        related=(
            "mechanical/Z-3102",
            "mechanical/Z-3104",
            "mechanical/Z-1107",
            "mechanical/Z-4408",
        ),
        formula=_formula,
    )
)
