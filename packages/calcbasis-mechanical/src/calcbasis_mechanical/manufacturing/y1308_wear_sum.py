"""mechanical/Y-1308 — tool wear summed over several speeds."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_LIFE, WEAR_SUM, scope_error

CALC_ID = "mechanical/Y-1308"


def _formula(v, ctx):
    n, constant = v["taylor_exponent"], v["taylor_constant"]
    time = sum(s["cutting_time"] for s in v["stages"])
    if time <= 0.0:
        raise scope_error(CALC_ID, "no time in the cut.", "Give at least one stage with a time above zero.")
    logs = [math.log(s["cutting_speed"] / constant) / n for s in v["stages"]]
    if max(logs) > 20.0:
        raise scope_error(CALC_ID, "a speed is far above the constant.", "Check the constant and the exponent.")
    used = [s["cutting_time"] * math.exp(max(x, -300.0)) for s, x in zip(v["stages"], logs, strict=True)]
    wear = sum(used)
    parts = v["usable_share"] / 100.0 / wear
    if parts < 1.0:
        ctx.warn("edge_does_not_last", "One edge does not last for a whole part.")
    return {
        "wear_per_part": 100.0 * wear,
        "parts_per_edge": parts,
        "whole_parts": math.floor(parts * (1.0 + 1e-9)) if parts < 1e15 else parts,
        "equivalent_speed": constant * (wear / time) ** n,
        "worst_stage": used.index(max(used)) + 1,
        "worst_share": 100.0 * max(used) / wear,
        "total_time": time,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tool wear summed over several speeds",
        version="1.0.0",
        summary="Share of the tool life used by a part that is cut at several speeds, from Taylor's equation, with the parts per edge, the stage that wears most, and the constant speed with the same wear.",
        keywords=(
            "tool wear sum",
            "cumulative tool life",
            "Taylor equation",
            "parts per edge",
            "variable cutting speed",
            "累计磨损",
            "刀具寿命",
            "变速切削",
            "每刃件数",
        ),
        inputs=(
            Param(
                "stages",
                "Stages of the cut of one part.",
                kind="table",
                fields=(
                    Param(
                        "cutting_speed",
                        "Cutting speed.",
                        unit="m/min",
                        symbol="v_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("cutting_time", "Time in the cut.", unit="min", symbol="t_i", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=40,
            ),
            Param(
                "taylor_exponent",
                "Exponent n of v·Tⁿ = C.",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "taylor_constant",
                "Constant C: cutting speed for a life of one minute.",
                unit="m/min",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "usable_share",
                "Share of the life that is used before the edge is changed.",
                unit="percent",
                symbol="u",
                required=False,
                default=100.0,
                default_reason="full life",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("wear_per_part", "Share of the life used per part.", "percent", "D"),
            Output("parts_per_edge", "Parts per edge.", "1", "N_e"),
            Output("whole_parts", "Whole parts per edge.", "1", "N_w"),
            Output("equivalent_speed", "Constant speed with the same wear in the same time.", "m/min", "v_e"),
            Output("worst_stage", "Number of the stage with the most wear.", "1", "i_m"),
            Output("worst_share", "Its share of the wear.", "percent", "q_m"),
            Output("total_time", "Time in the cut per part.", "min", "t"),
        ),
        formulas=(
            "T_i = (C/v_i)^(1/n)",
            "D = Σ t_i/T_i",
            "N_e = u/D",
            "v_e = C·(D/Σ t_i)^n",
        ),
        assumptions=(
            "Wear adds up linearly, whatever the order of the stages.",
            "Feed and depth are those of the tests behind n and C.",
        ),
        limitations=(
            "Interrupted cuts and changes of feed or depth need their own constants.",
            "Below the speed range of the tests built-up edges make the real life shorter.",
        ),
        sources=(
            WEAR_SUM,
            NPTEL_LIFE,
        ),
        related=(
            "mechanical/Y-1304",
            "mechanical/Y-1305",
            "mechanical/Y-1404",
        ),
        formula=_formula,
    )
)
