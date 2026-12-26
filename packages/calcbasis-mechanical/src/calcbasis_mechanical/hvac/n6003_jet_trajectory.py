"""mechanical/N-6003 — path of a cold or warm air jet."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._airjet import FLOW, ROOM, SPEED, SUPPLY, TEMPERATURE_CONSTANT, VELOCITY_CONSTANT, archimedes, outlet_speed
from ._common import FLOW_ELEMENTS, JET_REVIEW

CALC_ID = "mechanical/N-6003"


def _formula(v, ctx):
    area, x, room = v["outlet_area"], v["distance"], v["room_temperature"]
    k1, k2, difference = v["velocity_constant"], v["temperature_constant"], v["supply_temperature"] - room
    speed, size = outlet_speed(CALC_ID, v, area), math.sqrt(area)
    number, slope = archimedes(difference, size, room, speed), math.tan(math.radians(v["angle"]))
    bend = 0.47 * k2 / k1**2 * number / area  # per m²
    drop = bend * x**3
    rise = x * slope + math.copysign(drop, difference)
    if number > 0.1:
        ctx.warn("weak_jet", "The Archimedes number is above 0.1: buoyancy rules this jet and its path is uncertain.")
    if drop > x:
        ctx.warn("steep_path", "The path is steeper than 45° here, beyond what the equation was made for.")
    if k1 * size > x:
        ctx.warn("in_the_core", "The point lies in the core, where the jet still has the state of the outlet.")
    out = {
        "rise": rise,
        "archimedes": number,
        "outlet_velocity": speed,
        "velocity": speed * min(1.0, k1 * size / x),
        "jet_temperature": room + difference * min(1.0, k2 * size / x),
        "drop": drop,
    }
    if v["angle"] == 0.0:
        out["drop_koestel"] = 0.02 * abs(difference) / (math.sqrt(2.0) * k1 * speed**2) * x**3 / size
    start, zone = v["outlet_height"], v["zone_height"]
    if start is not None:
        out["height"] = start + rise
        if out["height"] < 0.0:
            ctx.warn("on_the_floor", "The axis would be below the floor: the jet has landed before this distance.")
        if difference < 0.0 and start > zone:

            def above(d: float) -> float:
                return start - zone + d * slope - bend * d**3

            high = 1.0
            while above(high) > 0.0:
                high *= 2.0
            low = 0.0
            for _ in range(100):
                middle = 0.5 * (low + high)
                low, high = (middle, high) if above(middle) > 0.0 else (low, middle)
            out["reach"] = high
            if x > high:
                ctx.warn("in_the_zone", "The jet reaches the occupied zone before this distance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Path of a cold or warm air jet from a nozzle or grille: drop, rise and throw",
        version="1.0.0",
        summary=(
            "Path of the axis of an air jet that is colder or warmer than the room, blown level or at an angle, "
            "with the Archimedes number, the velocity and temperature at a distance, and the distance at which a "
            "cold jet comes down to the occupied zone."
        ),
        keywords=(
            "nonisothermal jet",
            "jet trajectory",
            "jet drop",
            "nozzle throw and drop",
            "Archimedes number",
            "cold air jet",
            "inclined jet",
            "非等温射流",
            "射流轨迹",
            "射流落差",
            "喷口送风",
            "阿基米德数",
        ),
        inputs=(
            FLOW,
            SPEED,
            Param(
                "outlet_area",
                "Effective area of the outlet: its opening times the discharge coefficient (0.65 to 0.9).",
                unit="m**2",
                symbol="A_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            VELOCITY_CONSTANT,
            TEMPERATURE_CONSTANT,
            SUPPLY,
            ROOM,
            Param(
                "distance",
                "Level distance from the outlet.",
                unit="m",
                symbol="x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle",
                "Angle of the outlet above the horizontal; negative downwards.",
                unit="deg",
                symbol="α_0",
                hard_min=-45.0,
                hard_max=45.0,
                default=0.0,
                default_reason="level outlet",
            ),
            Param(
                "outlet_height",
                "Height of the outlet above the floor.",
                unit="m",
                symbol="h_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "zone_height",
                "Height of the occupied zone.",
                unit="m",
                symbol="h_z",
                hard_min=0.0,
                default=1.8,
                default_reason="standing persons",
            ),
        ),
        outputs=(
            Output("rise", "Height of the axis above the outlet at the distance; negative below it.", "m", "z"),
            Output("archimedes", "Archimedes number of the outlet.", "1", "Ar_0"),
            Output("outlet_velocity", "Velocity in the outlet.", "m/s", "v_0"),
            Output("velocity", "Velocity on the axis.", "m/s", "v_x"),
            Output("jet_temperature", "Temperature on the axis.", "degC", "t_x"),
            Output("drop", "Part of the path that comes from the temperature, without its sign.", "m", "z_b"),
            Output("drop_koestel", "The same after the equation of Koestel for level jets.", "m", "z_K"),
            Output("height", "Height of the axis above the floor.", "m", "h_x"),
            Output("reach", "Distance at which a cold jet reaches the occupied zone.", "m", "x_z"),
        ),
        formulas=(
            "v_0 = v_s, or V/(3600·A_0)",
            "Ar_0 = g·|t_s − t_r|·√A_0/((t_r + 273.15)·v_0²)",
            "z_b = 0.47·(K_2/K_1²)·Ar_0·√A_0·(x/√A_0)³",
            "z = x·tan α_0 − z_b for a cold jet, + z_b for a warm one",
            "v_x = v_0·K_1·√A_0/x, not above v_0",
            "t_x = t_r + (t_s − t_r)·K_2·√A_0/x, not beyond t_s",
            "z_K = 0.02·|t_s − t_r|·A_0/(√2·K_1·v_0²)·(x/√A_0)³",
            "h_x = h_0 + z",
            "h_z = h_0 + x_z·tan α_0 − 0.47·(K_2/K_1²)·Ar_0·√A_0·(x_z/√A_0)³",
        ),
        assumptions=(
            "The jet is compact: from a round, square or slightly oblong outlet, or a nozzle.",
            "It spreads freely in a room of one temperature, away from the ceiling and from other jets.",
        ),
        limitations=(
            (
                "The factor 0.47 of the path has a scatter of ±0.06. The equation of Koestel gives another drop; take "
                "the difference as the uncertainty."
            ),
            "The jet is wide: its lower edge comes down earlier than its axis.",
            "In a high hall with warmer air near the roof a cold jet falls less than calculated.",
            "For opposed nozzles GB 50736 takes 90 % of the way to the middle as the throw.",
            "Real outlets differ: use the constants or the throw that the maker has measured.",
        ),
        sources=(
            JET_REVIEW,
            FLOW_ELEMENTS,
        ),
        related=(
            "mechanical/N-6001",
            "mechanical/N-6004",
            "mechanical/N-6009",
        ),
        formula=_formula,
    )
)
