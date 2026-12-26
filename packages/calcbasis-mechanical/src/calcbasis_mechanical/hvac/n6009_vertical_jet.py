"""mechanical/N-6009 — vertical jet of warm or cold air."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._airjet import FLOW, ROOM, SPEED, SUPPLY, TEMPERATURE_CONSTANT, VELOCITY_CONSTANT, archimedes, outlet_speed
from ._common import FLOW_ELEMENTS, JET_REVIEW, missing, scope_error

CALC_ID = "mechanical/N-6009"


def _formula(v, ctx):
    slot, area, y = v["slot_width"], v["outlet_area"], v["distance"]
    if (slot is None) == (area is None):
        if slot is None:
            raise missing(CALC_ID, "the size of the outlet is missing.", "Give outlet_area or slot_width.")
        raise scope_error(CALC_ID, "an area and a slot width are both given.", "Give one of them.")
    if slot is not None and v["flow"] is not None:
        raise scope_error(CALC_ID, "a slot needs its velocity, not a flow.", "Give supply_velocity.")
    speed = outlet_speed(CALC_ID, v, area)
    size, power, factor = (math.sqrt(area), 1.0, 2.5) if slot is None else (slot, 0.5, 1.8)
    k1, k2, room = v["velocity_constant"], v["temperature_constant"], v["room_temperature"]
    difference = v["supply_temperature"] - room
    number = archimedes(difference, size, room, speed)
    push, exponent = factor * k2 / k1**2 * number, 1.0 + power
    against = difference != 0.0 and (difference > 0.0) == (v["direction"] == "down")
    out = {"archimedes": number, "outlet_velocity": speed}
    term = push * (y / size) ** exponent
    if against:
        out["reach"] = size * push ** (-1.0 / exponent)
        if term >= 1.0:
            ctx.warn("beyond_reach", "The jet turns back before this distance.")
            return {**out, "velocity": 0.0, "buoyancy_factor": 0.0}
        term = -term
    lift, decay = (1.0 + term) ** (1 / 3), (size / y) ** power
    if k1 * decay > 1.0:
        ctx.warn("in_the_core", "The point lies in the core, where the jet still has the state of the outlet.")
    out["buoyancy_factor"] = lift
    out["velocity"] = speed * min(1.0, k1 * decay) * lift
    out["jet_temperature"] = room + difference * min(1.0, k2 * decay / lift)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vertical jet of warm or cold air: velocity, temperature and reach",
        version="1.0.0",
        summary=(
            "Velocity and temperature on the axis of an air jet blown straight down or up that is warmer or "
            "colder than the room, and how far it gets when buoyancy works against it, for example warm air from "
            "the ceiling of a high hall."
        ),
        keywords=(
            "vertical air jet",
            "warm air downwards",
            "heating from the ceiling",
            "jet penetration depth",
            "buoyant jet",
            "high hall heating",
            "垂直射流",
            "热风下送",
            "射流穿透深度",
            "高大空间送热风",
            "非等温垂直射流",
        ),
        inputs=(
            Param(
                "direction",
                "Direction of the jet.",
                kind="choice",
                choices=("down", "up"),
                default="down",
                default_reason="outlet in the ceiling",
            ),
            FLOW,
            SPEED,
            Param(
                "outlet_area",
                "Effective area of a compact outlet.",
                unit="m**2",
                symbol="A_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "slot_width",
                "Effective width of a long slot with its velocity, instead of the area.",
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
            Param("distance", "Distance from the outlet.", unit="m", symbol="y", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("velocity", "Velocity on the axis; 0 beyond the reach of the jet.", "m/s", "v_y"),
            Output("jet_temperature", "Temperature on the axis.", "degC", "t_y"),
            Output("archimedes", "Archimedes number of the outlet.", "1", "Ar_0"),
            Output("outlet_velocity", "Velocity in the outlet.", "m/s", "v_0"),
            Output("buoyancy_factor", "Velocity over that of a jet at room temperature.", "1", "K_n"),
            Output("reach", "Greatest distance that the jet gets against buoyancy.", "m", "y_m"),
        ),
        formulas=(
            "v_0 = v_s, or V/(3600·A_0); a = √A_0, or b for a slot",
            "Ar_0 = g·|t_s − t_r|·a/((t_r + 273.15)·v_0²)",
            "compact: K_n = [1 ± 2.5·(K_2/K_1²)·Ar_0·(y/√A_0)²]^(1/3)",
            "slot: K_n = [1 ± 1.8·(K_2/K_1²)·Ar_0·(y/b)^(3/2)]^(1/3)",
            "v_y = v_0·K_1·K_n·√A_0/y, for a slot v_0·K_1·K_n·√(b/y)",
            "t_y = t_r + (t_s − t_r)·K_2·√A_0/(K_n·y), for a slot with √(b/y), not beyond t_s",
            "y_m = distance at which K_n = 0, with the minus sign",
        ),
        assumptions=(
            "Plus holds when buoyancy helps (cold air down, warm air up), minus when it works against the jet.",
            "The jet spreads freely in a room of one temperature.",
        ),
        limitations=(
            "Near its turning point the jet is wide and unsteady: aim for a reach well beyond the occupied zone.",
            "Warm air under the roof lowers the buoyancy and lets a warm jet get further.",
            "Real outlets differ: use the constants or the throw that the maker has measured.",
        ),
        sources=(
            JET_REVIEW,
            FLOW_ELEMENTS,
        ),
        related=(
            "mechanical/N-6003",
            "mechanical/N-6001",
        ),
        formula=_formula,
    )
)
