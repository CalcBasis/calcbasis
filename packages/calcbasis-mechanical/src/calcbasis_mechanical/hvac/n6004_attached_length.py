"""mechanical/N-6004 — attached length of a cold ceiling jet."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._airjet import FLOW, ROOM, SPEED, SUPPLY, TEMPERATURE_CONSTANT, VELOCITY_CONSTANT, archimedes, outlet_speed
from ._common import JET_REVIEW, missing, scope_error

CALC_ID = "mechanical/N-6004"


def _formula(v, ctx):
    slot, k1, k2 = v["jet"] == "linear", v["velocity_constant"], v["temperature_constant"]
    size, other = (v["slot_width"], v["outlet_area"]) if slot else (v["outlet_area"], v["slot_width"])
    if size is None:
        needed = "slot_width" if slot else "outlet_area"
        raise missing(CALC_ID, f"a {v['jet']} jet needs {needed}.", f"Give {needed}.")
    if other is not None:
        raise scope_error(CALC_ID, "an area and a slot width are both given.", "Give the one of the chosen jet.")
    if slot and v["flow"] is not None:
        raise scope_error(CALC_ID, "a slot needs its velocity, not a flow.", "Give supply_velocity.")
    room, difference = v["room_temperature"], v["room_temperature"] - v["supply_temperature"]
    if difference <= 0.0:
        raise scope_error(CALC_ID, "the supply air is not colder than the room.", "Warm air stays at the ceiling.")
    speed = outlet_speed(CALC_ID, v, size)
    size = size if slot else math.sqrt(size)
    number = archimedes(difference, size, room, speed)
    if slot:
        length, power = 0.4 * k1 ** (4 / 3) * size / (k2 * number) ** (2 / 3), 0.75
    else:
        length, power = (0.55 if v["jet"] == "compact" else 0.45) * k1 * size / math.sqrt(k2 * number), 1.0
    out = {"attached_length": length, "archimedes": number, "outlet_velocity": speed}
    if v["room_length"] is not None:
        share = out["share"] = length / v["room_length"]
        out["needed_velocity"] = speed * (0.6 / share) ** power
        if share < 0.6 * (1.0 - 1e-9):
            ctx.warn("early_separation", "The jet leaves the ceiling before 60 % of the room and can cause draughts.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Attached length of a cold air jet along the ceiling",
        version="1.0.0",
        summary=(
            "Distance over which a cold air jet clings to the ceiling before it separates and falls, its share of "
            "the room length, and the outlet velocity that keeps it attached for 60 % of the room."
        ),
        keywords=(
            "ceiling jet",
            "wall jet separation",
            "Coanda effect",
            "attached jet length",
            "cold air dumping",
            "penetration length",
            "贴附射流",
            "贴附长度",
            "贴附侧送",
            "冷射流脱离",
            "康达效应",
        ),
        inputs=(
            Param(
                "jet",
                "Form of the jet: compact (grille or part of a circle), linear (long slot) or radial (all round).",
                kind="choice",
                choices=("compact", "linear", "radial"),
                default="compact",
                default_reason="side wall grille",
            ),
            FLOW,
            SPEED,
            Param(
                "outlet_area",
                "Effective area of a compact or radial outlet.",
                unit="m**2",
                symbol="A_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "slot_width",
                "Effective width of a slot, for a linear jet with its velocity.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            VELOCITY_CONSTANT,
            TEMPERATURE_CONSTANT,
            SUPPLY,
            ROOM,
            Param(
                "room_length",
                "Length of the room in the direction of the jet.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("attached_length", "Distance at which the jet leaves the ceiling.", "m", "x_s"),
            Output("archimedes", "Archimedes number of the outlet.", "1", "Ar_0"),
            Output("outlet_velocity", "Velocity in the outlet.", "m/s", "v_0"),
            Output("share", "Attached length over the length of the room.", "1", "s_L"),
            Output("needed_velocity", "Outlet velocity for an attached length of 60 % of the room.", "m/s", "v_n"),
        ),
        formulas=(
            "v_0 = v_s, or V/(3600·A_0); a = √A_0, or b for a slot",
            "Ar_0 = g·(t_r − t_s)·a/((t_r + 273.15)·v_0²)",
            "compact: x_s = 0.55·K_1·√A_0/√(K_2·Ar_0)",
            "radial: x_s = 0.45·K_1·√A_0/√(K_2·Ar_0)",
            "linear: x_s = 0.4·K_1^(4/3)·b/(K_2·Ar_0)^(2/3)",
            "s_L = x_s/L",
            "v_n = v_0·(0.6/s_L), for a slot v_0·(0.6/s_L)^(3/4)",
        ),
        assumptions=(
            "The outlet lies at the ceiling and the jet clings to it from the start.",
            "The ceiling is smooth; lamps and beams across the jet throw it off early.",
        ),
        limitations=(
            "Take the constants of the jet along the ceiling, not of the free jet.",
            "Other sources give factors that differ by up to a third. Use the result to compare outlets.",
            "A jet that stays attached for about 60 % of the room was found enough to avoid cold draughts.",
            "Real outlets differ: use the constants or the throw that the maker has measured.",
        ),
        sources=(JET_REVIEW,),
        related=(
            "mechanical/N-6003",
            "mechanical/N-6005",
            "mechanical/N-6104",
        ),
        formula=_formula,
    )
)
