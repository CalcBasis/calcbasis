"""mechanical/N-6110 — cold air from a high window or wall."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FLOW_ELEMENTS, GRAVITY, ZERO, scope_error

CALC_ID = "mechanical/N-6110"


def _formula(v, ctx):
    difference, x = v["room_temperature"] - v["surface_temperature"], v["distance"]
    if difference <= 0.0:
        raise scope_error(CALC_ID, "the surface is not colder than the room.", "No cold air falls along it.")
    drive = math.sqrt(v["surface_height"] * difference)
    if x < 0.4:
        speed = 0.055 * drive
    elif x <= 2.0:
        speed = 0.095 * drive / (x + 1.32)
    else:
        speed = 0.028 * drive
    grashof = GRAVITY * difference * v["surface_height"] ** 3 / ((v["room_temperature"] + ZERO) * 15e-6**2)
    if not 1.12e10 <= grashof <= 3.85e10:
        ctx.warn("outside_tests", "The Grashof number lies outside the tests behind these equations.")
    if speed > v["allowed_velocity"] * (1.0 + 1e-9):
        ctx.warn("draught", "The air is faster than allowed at this distance.")
    return {
        "velocity": speed,
        "air_temperature": v["room_temperature"] - (0.30 - 0.034 * x) * difference,
        "difference": difference,
        "largest_height": v["surface_height"] * (v["allowed_velocity"] / speed) ** 2,
        "grashof": grashof,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cold air from a high window or wall: velocity and temperature along the floor",
        version="1.0.0",
        summary=(
            "Highest velocity and lowest temperature of the cold air that falls along a high glass wall and "
            "spreads over the floor, at a distance from the wall, and the highest wall that keeps to an allowed "
            "velocity."
        ),
        keywords=(
            "cold downdraught",
            "downdraft at windows",
            "glazed facade comfort",
            "draught risk at glass walls",
            "floor air velocity",
            "cold window",
            "冷风下沉",
            "玻璃幕墙冷气流",
            "下降冷气流",
            "窗边吹风感",
            "冷壁面",
        ),
        inputs=(
            Param(
                "surface_height",
                "Height of the cold surface.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "surface_temperature",
                "Mean temperature of the inner surface.",
                unit="degC",
                symbol="t_w",
                hard_min=-30.0,
                hard_max=50.0,
            ),
            Param(
                "room_temperature",
                "Air temperature in the occupied zone.",
                unit="degC",
                symbol="t_r",
                hard_min=0.0,
                hard_max=50.0,
            ),
            Param(
                "distance", "Distance from the wall along the floor.", unit="m", symbol="x", hard_min=0.0, hard_max=7.0
            ),
            Param(
                "allowed_velocity",
                "Allowed velocity in the occupied zone.",
                unit="m/s",
                symbol="v_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=0.2,
                default_reason="common limit in winter",
            ),
        ),
        outputs=(
            Output("velocity", "Highest velocity near the floor.", "m/s", "v_x"),
            Output("air_temperature", "Lowest air temperature near the floor.", "degC", "t_x"),
            Output("difference", "Room above the surface.", "delta_degC", "Δt_w"),
            Output("largest_height", "Highest surface that keeps to the allowed velocity here.", "m", "H_m"),
            Output("grashof", "Grashof number of the surface.", "1", "Gr"),
        ),
        formulas=(
            "Δt_w = t_r − t_w",
            "x < 0.4 m: v_x = 0.055·√(H·Δt_w)",
            "0.4 ≤ x ≤ 2 m: v_x = 0.095·√(H·Δt_w)/(x + 1.32)",
            "x > 2 m: v_x = 0.028·√(H·Δt_w)",
            "t_x = t_r − (0.30 − 0.034·x)·Δt_w",
            "H_m = H·(v_a/v_x)²",
            "Gr = g·Δt_w·H³/((t_r + 273.15)·ν²), ν = 15·10⁻⁶ m²/s",
        ),
        assumptions=(
            "The surface is flat and wide, without ledges, and nothing warms the air at its foot.",
            "The air in the room is otherwise still.",
        ),
        limitations=(
            (
                "Measured in a room 7 m deep, for Grashof numbers of 1.1·10¹⁰ to 3.9·10¹⁰. Higher walls lie outside "
                "the tests."
            ),
            (
                "A ledge or beam 0.6 m wide at half height lowers the velocity near the wall to that of a wall half "
                "as high; beyond 2 m it does not help."
            ),
            "Heat or supply air at the foot of the glass changes the flow; then these equations do not hold.",
        ),
        sources=(FLOW_ELEMENTS,),
        related=(
            "mechanical/N-6101",
            "mechanical/N-1106",
        ),
        formula=_formula,
    )
)
