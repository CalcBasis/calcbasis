"""mechanical/Y-1307 — tool life from flank wear readings."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_LIFE, scope_error

CALC_ID = "mechanical/Y-1307"


def _formula(v, ctx):
    rows, limit = v["readings"], v["limit_wear"]
    for a, b in zip(rows, rows[1:], strict=False):
        if b["time"] <= a["time"] or b["wear"] < a["wear"]:
            raise scope_error(CALC_ID, "time must rise and wear must not fall from row to row.", "Sort the readings.")
    if rows[0]["wear"] >= limit:
        raise scope_error(CALC_ID, "the first reading is already at the limit.", "Add an earlier reading.")
    pair = next(((a, b) for a, b in zip(rows, rows[1:], strict=False) if b["wear"] >= limit), None)
    if pair is None:
        pair = (rows[-2], rows[-1])
        if pair[1]["wear"] <= pair[0]["wear"]:
            raise scope_error(CALC_ID, "the wear did not grow between the last two readings.", "Go on with the test.")
        ctx.warn(
            "extended", "The limit was not reached: the last two readings were extended. Wear speeds up at the end."
        )
    a, b = pair
    rate = (b["wear"] - a["wear"]) / (b["time"] - a["time"])
    life = a["time"] + (limit - a["wear"]) / rate
    out = {"tool_life": life, "wear_rate": 1000.0 * rate, "remaining_life": max(0.0, life - rows[-1]["time"])}
    if v["part_time"] is not None:
        parts = life / v["part_time"]
        if parts > 1.0e9:
            raise scope_error(CALC_ID, "that is an absurd number of parts.", "Check part_time.")
        out["parts_per_edge"] = math.floor(parts * (1.0 + 1e-9))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tool life from flank wear readings",
        version="1.0.1",
        summary="Time at which the flank wear of a tool reaches the limit, read between measured points or extended from the last two, with the wear rate and the number of parts per edge.",
        keywords=(
            "flank wear",
            "VB",
            "tool life criterion",
            "wear curve",
            "后刀面磨损",
            "磨钝标准",
            "刀具寿命",
            "磨损曲线",
        ),
        inputs=(
            Param(
                "readings",
                "Wear readings in order of time.",
                kind="table",
                fields=(
                    Param(
                        "time",
                        "Cutting time up to the reading.",
                        unit="min",
                        symbol="t",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("wear", "Width of the flank wear land.", unit="mm", symbol="V_B", hard_min=0.0),
                ),
                min_rows=2,
                max_rows=100,
            ),
            Param(
                "limit_wear",
                "Flank wear at which the edge counts as worn.",
                unit="mm",
                symbol="V_x",
                required=False,
                default=0.3,
                default_reason="the usual limit in tests named by the source",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "part_time",
                "Cutting time per part.",
                unit="min",
                symbol="t_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tool_life", "Cutting time until the wear limit.", "min", "T"),
            Output("wear_rate", "Wear per minute at the limit.", "um/min", "w"),
            Output(
                "remaining_life",
                "Time left after the last reading, 0 if the limit was reached before it.",
                "min",
                "T_r",
            ),
            Output("parts_per_edge", "Whole parts per edge.", "1", "N"),
        ),
        formulas=(
            "T = t_i + (V_x − V_i)·(t_j − t_i)/(V_j − V_i)",
            "N = floor(T/t_c)",
        ),
        assumptions=("The wear grows evenly between two readings.",),
        limitations=(
            "Crater wear, chipping or a poor surface can end the life before the flank wear does.",
            "Take several edges: the life of single edges scatters widely.",
        ),
        sources=(NPTEL_LIFE,),
        related=(
            "mechanical/Y-1304",
            "mechanical/Y-1305",
            "mechanical/Y-1404",
        ),
        formula=_formula,
    )
)
