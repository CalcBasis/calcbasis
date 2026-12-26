"""mechanical/Z-5407 — cycle time of a turntable or lift transfer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MOVE_TIME

CALC_ID = "mechanical/Z-5407"


def _time(path: float, ramp: float) -> float:
    """Time of a move from rest to rest; path is distance over speed, ramp speed over acceleration, both in s."""
    return path + ramp if path >= ramp else 2.0 * math.sqrt(path * ramp)


def _formula(v, ctx):
    moves = sum(_time(r["distance"] / 1000.0 / r["speed"], r["speed"] / r["acceleration"]) for r in v["moves"])
    turn = 0.0
    if v["turn_angle"] > 0.0:
        if v["turn_speed"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: turn_speed is needed.", hint="Give the speed of the table.")
        turn = _time(v["turn_angle"] / (6.0 * v["turn_speed"]), v["turn_ramp"])
    total = moves + (2.0 if v["turns_back"] == "yes" else 1.0) * turn + v["fixed_time"]
    out = {"cycle_time": total, "throughput": 3600.0 / total, "move_time": moves, "turn_time": turn}
    if v["wanted_flow"] is not None:
        out["utilisation"] = v["wanted_flow"] * total / 3600.0
        if out["utilisation"] > 1.0:
            ctx.warn("too_slow", "The transfer is too slow for the wanted flow.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cycle time of a turntable or lift transfer",
        version="1.0.0",
        summary="Time per load and loads per hour of a turntable, lift transfer or shuttle from its moves with speed and ramp, a turn there and back, and fixed times.",
        keywords=(
            "turntable cycle time",
            "pallet transfer",
            "lift transfer",
            "chain transfer takt",
            "pallets per hour",
            "转台节拍",
            "顶升移载",
            "托盘移载",
            "循环时间",
            "每小时托盘",
        ),
        inputs=(
            Param(
                "moves",
                "Straight moves, one after the other: running in, lifting, running out and so on.",
                kind="table",
                fields=(
                    Param("distance", "Distance.", unit="mm", symbol="x_i", hard_min=0.0, hard_min_exclusive=True),
                    Param("speed", "Highest speed.", unit="m/s", symbol="v_i", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "acceleration",
                        "Acceleration and deceleration.",
                        unit="m/s**2",
                        symbol="a_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=12,
            ),
            Param(
                "turn_angle",
                "Angle of the turn, 0 without a turntable.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="no turntable",
                hard_min=0.0,
                hard_max=360.0,
            ),
            Param(
                "turn_speed",
                "Highest speed of the turntable.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "turn_ramp",
                "Time from rest to this speed.",
                unit="s",
                symbol="t_r",
                required=False,
                default=0.0,
                default_reason="no ramp",
                hard_min=0.0,
            ),
            Param(
                "turns_back",
                "Whether the table turns back before the next load.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="yes",
                default_reason="the next load comes from the same side",
            ),
            Param(
                "fixed_time",
                "Sensor, clamp and control times per cycle.",
                unit="s",
                symbol="t_f",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "wanted_flow",
                "Loads per hour wanted.",
                unit="1/hour",
                symbol="q_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("cycle_time", "Time per load.", "s", "T"),
            Output("throughput", "Loads per hour.", "1/hour", "q"),
            Output("move_time", "Time of the straight moves.", "s", "t_m"),
            Output("turn_time", "Time of one turn.", "s", "t_t"),
            Output("utilisation", "Wanted flow over throughput.", "1", "u"),
        ),
        formulas=(
            "t_i = x_i/v_i + v_i/a_i if x_i ≥ v_i²/a_i, else 2·√(x_i/a_i)",
            "t_t = α/(6·n) + t_r if α ≥ 6·n·t_r, else 2·√(α·t_r/(6·n))",
            "T = Σ t_i + k·t_t + t_f, q = 3600/T; k = 2 with a turn back, else 1",
        ),
        assumptions=("All steps follow one after the other, each from rest to rest with equal ramps.",),
        limitations=(
            "Steps that overlap, for example a load running in while the last one leaves, shorten the cycle: list only what is not covered by another step.",
            "The ramps must not let the load slip or tip, see mechanical/Z-5111.",
        ),
        sources=(MOVE_TIME,),
        related=(
            "mechanical/Z-5401",
            "mechanical/Z-5403",
            "mechanical/Z-5111",
        ),
        formula=_formula,
    )
)
