"""mechanical/N-4211 — purging of smoke with fresh air."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NBS_141, missing, scope_error

CALC_ID = "mechanical/N-4211"


def _formula(v, ctx):
    start, end, time, rate = v["initial_level"], v["final_level"], v["time"], v["air_changes"]
    if sum(x is None for x in (end, time, rate)) != 1:
        raise missing(CALC_ID, "give exactly two of final_level, time and air_changes.", "The third one follows.")
    if end is not None and end >= start:
        raise scope_error(CALC_ID, "the end value is not below the start value.", "Purging only lowers the level.")
    if rate is None:
        rate = 60.0 / time * math.log(start / end)
    elif time is None:
        time = 60.0 / rate * math.log(start / end)
    else:
        if rate * time / 60.0 > 100.0:
            raise scope_error(CALC_ID, "no smoke would be left to calculate.", "Take a shorter time.")
        end = start * math.exp(-rate * time / 60.0)
    out = {"rate": rate, "purge_time": time, "level": end, "dilution": start / end}
    if v["volume"] is not None:
        out["air_flow"] = rate * v["volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Purging smoke from a room with fresh air: rate, time and remaining smoke (NBS Handbook 141)",
        version="1.0.0",
        summary=(
            "Air changes that thin out the smoke in a room to a wanted share within a time, or the time or the "
            "remaining share for given air changes, after equations 2.6 and 2.7 of NBS Handbook 141."
        ),
        keywords=(
            "smoke purging",
            "smoke dilution",
            "air changes smoke removal",
            "contaminant decay",
            "purge time",
            "post-fire smoke clearance",
            "烟气稀释",
            "清除烟气时间",
            "换气次数 排烟",
            "灾后排烟",
            "烟气浓度衰减",
        ),
        inputs=(
            Param(
                "initial_level",
                "Smoke in the room at the start, for example as share of that in the fire room.",
                symbol="c_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.0,
                default_reason="counts from the start value",
            ),
            Param(
                "final_level",
                "Smoke at the end, in the same measure.",
                symbol="c_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "time",
                "Time of purging.",
                unit="min",
                symbol="t_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "air_changes",
                "Air changes per hour.",
                unit="1/h",
                symbol="n_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "volume",
                "Volume of the room, for the air flow.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("rate", "Air changes per hour.", "1/h", "n"),
            Output("purge_time", "Time of purging.", "min", "t"),
            Output("level", "Smoke at the end.", "1", "c"),
            Output("dilution", "Start value over end value.", "1", "d_c"),
            Output("air_flow", "Fresh air.", "m**3/h", "L"),
        ),
        formulas=(
            "c = c_0·e^(−n·t/60)",
            "n = (60/t)·ln(c_0/c)",
            "t = (60/n)·ln(c_0/c)",
            "d_c = c_0/c",
            "L = n·V_r",
        ),
        assumptions=(
            (
                "The air mixes completely and no smoke enters any more. Give two of the end value, the time and the "
                "air changes; the third follows."
            ),
        ),
        limitations=(
            (
                "A share of 1 % of the smoke in the fire area counts as fairly safe for sight. This says nothing "
                "about toxic gases."
            ),
            "Purging does not control the smoke of a fire that still burns in the room.",
            "Air that flows from the supply straight to the exhaust thins out nothing.",
            "The handbook is from 1983. The current NFPA 92 has to be bought and was not compared.",
        ),
        sources=(NBS_141,),
        related=(
            "mechanical/N-1204",
            "mechanical/N-4102",
        ),
        formula=_formula,
    )
)
