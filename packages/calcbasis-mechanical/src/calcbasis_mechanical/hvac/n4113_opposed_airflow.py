"""mechanical/N-4113 — air flow that holds back smoke at an opening."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, NBS_141, NISTIR_5516, ZERO, missing, scope_error
from ._smoke import AMBIENT

CALC_ID = "mechanical/N-4113"


def _formula(v, ctx):
    case, fire, wide, high = v["case"], v["heat_release"], v["opening_width"], v["opening_height"]
    if case != "next_room" and fire is None:
        raise missing(CALC_ID, "the heat release rate is missing.", "Give heat_release.")
    if case == "corridor":
        speed = calculated = 0.0292 * (1000.0 * fire / wide) ** (1 / 3)
    elif case == "next_room":
        if v["smoke_temperature"] is None:
            raise missing(CALC_ID, "the temperature of the smoke is missing.", "Give smoke_temperature.")
        excess = v["smoke_temperature"] - v["ambient_temperature"]
        if excess <= 0.0:
            raise scope_error(CALC_ID, "the smoke is not warmer than the air.", "It does not flow against the air.")
        speed = calculated = 0.64 * math.sqrt(GRAVITY * high * excess / (v["smoke_temperature"] + ZERO))
    else:
        if v["height_above_fire"] is None:
            raise missing(CALC_ID, "the height of the opening above the fire is missing.", "Give height_above_fire.")
        if v["height_above_fire"] < 3.0 * (1.0 - 1e-9):
            raise scope_error(
                CALC_ID,
                "the opening is less than 3 m above the base of the fire.",
                "The equation of the report begins at 3 m.",
            )
        calculated = 0.057 * (fire / v["height_above_fire"]) ** (1 / 3)
        speed = min(calculated, 1.0)
        if calculated > 1.0:
            ctx.warn("speed_limited", "More than 1 m/s would disturb the plume, so 1 m/s is used.")
    if speed > 1.5:
        ctx.warn("high_speed", "Many designers regard more than 1.5 m/s in doors as too costly.")
    return {"air_speed": speed, "air_flow": speed * wide * high, "calculated_speed": calculated}


register(
    Calculation(
        id=CALC_ID,
        name="Air speed that holds back smoke at an opening or in a corridor (NIST)",
        version="1.0.0",
        summary=(
            "Least mean speed of the air through an opening or along a corridor that keeps smoke from flowing "
            "against it, for a fire in a corridor, a fire in a room next to an atrium and a fire in the atrium, "
            "with the air flow it takes."
        ),
        keywords=(
            "opposed airflow",
            "critical velocity",
            "smoke backflow",
            "communicating space",
            "open doorway smoke control",
            "smoke backlayering",
            "临界风速",
            "对向气流",
            "防止烟气回流",
            "连通空间防烟",
            "门洞风速 美国方法",
        ),
        inputs=(
            Param(
                "case",
                "corridor: fire in or next to a corridor (Thomas). next_room: smoke in a room that opens to an atrium. atrium_fire: fire in the atrium, opening above it and below the smoke.",
                kind="choice",
                choices=("corridor", "next_room", "atrium_fire"),
                default="corridor",
                default_reason="corridor or door",
            ),
            Param(
                "heat_release",
                "Heat release rate into the corridor or of the fire in the atrium.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "opening_width",
                "Width of the corridor or opening.",
                unit="m",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_height",
                "Height of the corridor or opening.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "smoke_temperature",
                "Temperature of the smoke in the room; 74 °C is common with sprinklers.",
                unit="degC",
                symbol="t_f",
                hard_min=-20.0,
                hard_max=1200.0,
                required=False,
            ),
            AMBIENT,
            Param(
                "height_above_fire",
                "Height of the lower edge of the opening above the base of the fire, for a fire in the atrium.",
                unit="m",
                symbol="z",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("air_speed", "Least mean speed of the air.", "m/s", "v"),
            Output("air_flow", "Air flow through the opening.", "m**3/s", "V"),
            Output("calculated_speed", "Speed before the limit of 1 m/s.", "m/s", "v_c"),
        ),
        formulas=(
            "corridor: v_c = 0.0292·(1000·Q/W)^(1/3)",
            "next_room: v_c = 0.64·[g·H·(t_f − t_0)/(t_f + 273.15)]^(1/2)",
            "atrium_fire: v_c = 0.057·(Q/z)^(1/3)",
            "v = v_c, but at most 1 m/s for a fire in the atrium",
            "V = v·W·H",
        ),
        assumptions=(
            "The speed is a mean over the whole opening.",
            (
                "For the corridor the equation of Thomas is used with its usual constant; it is a rough estimate for "
                "doors."
            ),
        ),
        limitations=(
            "The corridor equation does not hold for fires cooled by sprinklers.",
            (
                "Much air feeds the fire. The reports advise against this method unless the fire is held down or fuel "
                "is scarce."
            ),
            (
                "The equation for the atrium is for openings 3 m or more above the base of the fire and below the "
                "smoke. For openings in the smoke use next_room."
            ),
            (
                "The report gives the equations of NFPA 92B of 1991. The current NFPA 92 has to be bought and was not "
                "compared."
            ),
        ),
        sources=(
            NBS_141,
            NISTIR_5516,
        ),
        related=(
            "mechanical/N-4205",
            "mechanical/N-4111",
        ),
        formula=_formula,
    )
)
