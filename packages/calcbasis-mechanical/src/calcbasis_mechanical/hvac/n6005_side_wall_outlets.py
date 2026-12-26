"""mechanical/N-6005 — side wall outlets that blow along the ceiling."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FLOW_ELEMENTS, NIELSEN_1999, scope_error

CALC_ID = "mechanical/N-6005"


def _formula(v, ctx):
    size, length = math.sqrt(v["outlet_area"]), v["room_length"]
    speed = v["total_flow"] / (3600.0 * v["outlets"] * v["outlet_area"])
    if speed > 60.0:
        raise scope_error(CALC_ID, f"the outlets would blow at {speed:.0f} m/s.", "Check the flow and the area.")
    reach = v["wall_jet_constant"] * size
    if reach >= length:
        raise scope_error(CALC_ID, "the room is shorter than the core of the jet.", "Use smaller outlets.")
    wall = speed * reach / length
    out = {
        "zone_velocity": v["return_ratio"] * wall,
        "outlet_velocity": speed,
        "wall_velocity": wall,
        "throw": speed * reach / v["end_velocity"],
        "throw_share": wall / v["end_velocity"],
        "least_number": max(1, math.ceil(v["outlets"] * v["return_ratio"] * wall / v["allowed_velocity"] - 1e-9)),
    }
    if v["temperature_difference"] is not None:
        out["end_difference"] = v["temperature_difference"] * reach / length
    if out["zone_velocity"] > v["allowed_velocity"] * (1.0 + 1e-9):
        ctx.warn("draught", "The velocity in the occupied zone is above the allowed one: use more outlets.")
    if out["throw_share"] < 0.5:
        ctx.warn("short_throw", "The jet ends in the first half of the room, so the far part gets little fresh air.")
    if speed > 7.5:
        ctx.warn("noisy", "Outlets above 7.5 m/s are too loud for most rooms.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Side wall outlets along the ceiling: number, throw and velocity in the occupied zone",
        version="1.0.0",
        summary=(
            "Velocity that side wall grilles near the ceiling cause at the far wall and in the occupied zone, "
            "their throw, the temperature difference that is left, and the least number of grilles for an allowed "
            "velocity."
        ),
        keywords=(
            "side wall grille",
            "high side wall outlet",
            "wall jet",
            "occupied zone velocity",
            "number of grilles",
            "grille selection",
            "侧送风口",
            "贴附侧送风",
            "侧送风口数量",
            "回流区风速",
            "工作区风速",
        ),
        inputs=(
            Param(
                "total_flow",
                "Supply air of the room.",
                unit="m**3/h",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("outlets", "Number of outlets.", symbol="n", hard_min=1.0, hard_max=1000.0, whole=True),
            Param(
                "outlet_area",
                "Effective area of the outlet: its opening times the discharge coefficient (0.65 to 0.9).",
                unit="m**2",
                symbol="A_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_jet_constant",
                "Velocity constant of the jet along the ceiling, from the maker; 3 to 10 in the source.",
                symbol="K_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
                soft_min=3.0,
                soft_max=10.0,
                range_reason="usual outlets",
            ),
            Param(
                "room_length",
                "Distance from the outlets to the opposite wall.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "return_ratio",
                "Highest velocity in the occupied zone over that of the jet at the far wall: 0.3 for a narrow jet to 0.7 for jets as wide as the room.",
                symbol="k_r",
                hard_min=0.1,
                hard_max=1.0,
                default=0.7,
                default_reason="jets side by side, safe side",
            ),
            Param(
                "allowed_velocity",
                "Allowed velocity in the occupied zone.",
                unit="m/s",
                symbol="v_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=0.25,
                default_reason="usual limit when cooling",
            ),
            Param(
                "end_velocity",
                "Velocity at the end of the throw.",
                unit="m/s",
                symbol="v_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=0.2,
                default_reason="end velocity for wall jets in the source",
            ),
            Param(
                "temperature_difference",
                "Room above supply air at the outlet.",
                unit="delta_degC",
                symbol="Δt_0",
                hard_min=0.0,
                hard_max=30.0,
                required=False,
            ),
        ),
        outputs=(
            Output("zone_velocity", "Highest velocity in the occupied zone.", "m/s", "v_z"),
            Output("outlet_velocity", "Velocity in the outlets.", "m/s", "v_0"),
            Output("wall_velocity", "Velocity that the jet would have at the far wall.", "m/s", "v_L"),
            Output("throw", "Distance at which the jet has the end velocity.", "m", "X"),
            Output("throw_share", "Throw over the length of the room.", "1", "s_X"),
            Output("least_number", "Least number of these outlets for the allowed velocity.", "1", "n_m"),
            Output("end_difference", "Temperature difference left in the jet at the far wall.", "delta_degC", "Δt_L"),
        ),
        formulas=(
            "v_0 = V/(3600·n·A_0)",
            "v_L = K_a·v_0·√A_0/L",
            "v_z = k_r·v_L",
            "X = K_a·v_0·√A_0/v_e, s_X = X/L",
            "n_m = k_r·K_a·V/(3600·√A_0·L·v_a), rounded up",
            "Δt_L = Δt_0·v_L/v_0",
        ),
        assumptions=(
            "The jets cling to the ceiling as far as the opposite wall: check with mechanical/N-6004.",
            "The room is 2 to 4 times as long as high and the far wall is free.",
            "The temperature in the jet falls like its velocity.",
        ),
        limitations=(
            ("A throw to 0.2 m/s equal to the length of the room gives about 0.15 m/s or less in the occupied zone."),
            "In rooms higher than usual add the height above 1.8 m to the length.",
            "Jets close together merge and slow down less.",
            "Real outlets differ: use the constants or the throw that the maker has measured.",
        ),
        sources=(
            FLOW_ELEMENTS,
            NIELSEN_1999,
        ),
        related=(
            "mechanical/N-6004",
            "mechanical/N-6006",
            "mechanical/N-6104",
        ),
        formula=_formula,
    )
)
