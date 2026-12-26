"""Parameters and equations shared by the calculations of air jets and outlets."""

from __future__ import annotations

from calcbasis import Param

from ._common import GRAVITY, ZERO, missing, scope_error

FLOW = Param(
    "flow",
    "Air flow of one outlet; or give its velocity.",
    unit="m**3/h",
    symbol="V",
    hard_min=0.0,
    hard_min_exclusive=True,
    required=False,
)
SPEED = Param(
    "supply_velocity",
    "Air velocity in the effective area of the outlet, instead of the flow.",
    unit="m/s",
    symbol="v_s",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=60.0,
    soft_max=15.0,
    range_reason="faster outlets are noisy",
    required=False,
)
VELOCITY_CONSTANT = Param(
    "velocity_constant",
    "Velocity constant of the outlet from its maker. Typical for free jets: compact 5.7, slot 2.2, radial 1.1; "
    "about 1.4 times as much along a ceiling.",
    symbol="K_1",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=20.0,
)
TEMPERATURE_CONSTANT = Param(
    "temperature_constant",
    "Temperature constant of the outlet from its maker. The review has 3.4 for a compact jet with a velocity "
    "constant of 5.3 and 1.7 for a slot with 1.8.",
    symbol="K_2",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=20.0,
)
SUPPLY = Param(
    "supply_temperature", "Temperature of the supply air.", unit="degC", symbol="t_s", hard_min=-20.0, hard_max=80.0
)
ROOM = Param(
    "room_temperature", "Temperature of the air in the room.", unit="degC", symbol="t_r", hard_min=-10.0, hard_max=50.0
)


def outlet_speed(calc_id: str, v, area: float) -> float:
    """Velocity in the outlet in m/s from the flow or the velocity that was given."""
    if (v["flow"] is None) == (v["supply_velocity"] is None):
        if v["flow"] is None:
            raise missing(calc_id, "the air of the outlet is missing.", "Give flow or supply_velocity.")
        raise scope_error(calc_id, "flow and velocity are both given.", "Give one of flow and supply_velocity.")
    speed = v["supply_velocity"] if v["flow"] is None else v["flow"] / (3600.0 * area)
    if speed > 60.0:
        raise scope_error(calc_id, f"the outlet would blow at {speed:.0f} m/s.", "Check the flow and the area.")
    return speed


def archimedes(difference: float, size: float, room: float, speed: float) -> float:
    """Archimedes number of an outlet for a temperature difference in K, taken without its sign."""
    return GRAVITY * abs(difference) * size / ((room + ZERO) * speed**2)
