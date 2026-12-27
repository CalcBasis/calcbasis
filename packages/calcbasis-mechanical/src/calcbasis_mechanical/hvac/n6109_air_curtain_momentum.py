"""mechanical/N-6109 — momentum an air curtain needs over a doorway."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-6109"


def _formula(v, ctx):
    height, width = v["opening_height"], v["opening_width"]
    inside = v["indoor_temperature"] + 273.15
    outside = v["outdoor_temperature"] + 273.15
    density_in = 353.0 / inside
    density_out = 353.0 / outside
    jet_temperature = v["jet_temperature"]
    jet_density = 353.0 / ((jet_temperature + 273.15) if jet_temperature is not None else inside)
    gradient = (density_out - density_in) * 9.80665
    neutral = v["neutral_height"]
    wind = v["wind_pressure"]
    steps = 2000
    force = 0.0
    position = 0.0
    while position < steps:
        lower = height * position / steps
        upper = height * (position + 1.0) / steps
        middle = 0.5 * (lower + upper)
        force += abs(gradient * (middle - neutral) + wind) * (upper - lower)
        position += 1.0
    largest = max(
        abs(gradient * (0.0 - neutral) + wind),
        abs(gradient * (height - neutral) + wind),
    )
    thickness = v["nozzle_width"]
    required_velocity = math.sqrt(v["momentum_ratio"] * force / (jet_density * thickness))
    out = {
        "pressure_force": force,
        "stack_difference": largest,
        "required_velocity": required_velocity,
        "required_flow": 3600.0 * thickness * width * required_velocity,
        "jet_density": jet_density,
    }
    velocity = v["jet_velocity"]
    if velocity is not None:
        momentum = jet_density * thickness * velocity**2
        out["jet_momentum"] = momentum
        out["jet_flow"] = 3600.0 * thickness * width * velocity
        asked = v["momentum_ratio"] * force
        out["momentum_margin"] = momentum / asked if asked > 0.0 else None
        if asked > 0.0 and momentum < asked:
            ctx.warn(
                "jet_too_weak",
                "The jet carries less momentum than it was asked for, so the air across the door pushes it aside.",
            )
    if force <= 0.0:
        ctx.warn(
            "nothing_to_stand_against",
            "The two temperatures are the same and there is no wind, so nothing crosses the door and the balance "
            "asks for no jet at all.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Momentum an air curtain over a doorway needs against the stack and the wind, and the air it blows",
        version="1.0.1",
        summary=(
            "Momentum an air curtain has to blow down a doorway to stand against the air that would otherwise "
            "cross it: the stack difference over the height of the opening and the wind pressure are added into "
            "one force on each metre of the door, the jet carries a momentum of its own that is the density times "
            "the thickness times the square of the velocity, and the two are set against each other to give the "
            "velocity the nozzle needs and the air it then blows."
        ),
        keywords=(
            "air curtain over a doorway",
            "jet momentum of an air curtain",
            "stack pressure over a door",
            "nozzle velocity of an air curtain",
            "air curtain flow rate",
            "空气幕风量",
            "射流动量平衡",
            "门洞热压差",
            "空气幕出口风速",
            "风幕机选型",
        ),
        inputs=(
            Param(
                "opening_height",
                "Height of the doorway the curtain covers.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "opening_width",
                "Width of the doorway, to work the whole flow out.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "indoor_temperature",
                "Air temperature inside the door.",
                unit="degC",
                symbol="t_n",
                hard_min=-40.0,
                hard_max=60.0,
            ),
            Param(
                "outdoor_temperature",
                "Air temperature outside the door.",
                unit="degC",
                symbol="t_w",
                hard_min=-50.0,
                hard_max=60.0,
            ),
            Param(
                "neutral_height",
                "Height of the neutral plane above the floor of the doorway, where the two pressures are equal. Without a value it is taken at the floor, which is the worst case; half the height is a common estimate for a room without other openings and gives about half the force.",
                unit="m",
                symbol="y_0",
                hard_min=-50.0,
                hard_max=50.0,
                default=0.0,
                default_reason="the neutral plane at the floor of the opening, which is the worst case for a door at the bottom of a tall room",
            ),
            Param(
                "wind_pressure",
                "Wind pressure on the door, which adds to the stack difference over the whole height. Give it negative where the wind draws air out.",
                unit="Pa",
                symbol="p_w",
                hard_min=-500.0,
                hard_max=500.0,
                default=0.0,
                default_reason="still air",
            ),
            Param(
                "nozzle_width",
                "Thickness of the jet where it leaves the nozzle.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "jet_velocity",
                "Velocity of the jet at the nozzle. Leave it out to get the velocity the balance asks for instead.",
                unit="m/s",
                symbol="v_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
                required=False,
            ),
            Param(
                "momentum_ratio",
                "Momentum the jet is asked to carry, as a multiple of the force it stands against. One is the bare balance; a curtain that really seals needs more, which the maker of the machine gives.",
                unit="1",
                symbol="k",
                hard_min=0.5,
                hard_max=50.0,
                default=1.0,
                default_reason="the bare balance of the two",
            ),
            Param(
                "jet_temperature",
                "Temperature of the air the curtain blows, which sets its density. Leave it out to take the indoor air.",
                unit="degC",
                symbol="t_j",
                hard_min=-40.0,
                hard_max=80.0,
                required=False,
            ),
        ),
        outputs=(
            Output("pressure_force", "Force the air across the door puts on each metre of its width.", "N/m", "F"),
            Output(
                "stack_difference",
                "Largest pressure difference over the height of the door, from the stack and the wind together.",
                "Pa",
                "Δp_m",
            ),
            Output(
                "jet_momentum",
                "Momentum the jet carries on each metre of the door, at the velocity that was given.",
                "N/m",
                "J",
            ),
            Output("required_velocity", "Velocity the nozzle needs for the momentum that was asked for.", "m/s", "v_r"),
            Output(
                "momentum_margin",
                "Momentum of the jet divided by the momentum it was asked for. At or above one the curtain holds.",
                "1",
                "r",
            ),
            Output("jet_flow", "Air the curtain blows at the velocity that was given.", "m**3/h", "L"),
            Output("required_flow", "Air the curtain blows at the velocity the balance asks for.", "m**3/h", "L_r"),
            Output("jet_density", "Density of the air the curtain blows.", "kg/m**3", "ρ_j"),
        ),
        formulas=(
            "Δp(y) = (ρ_w − ρ_n)·g·(y − y_0) + p_w",
            "F = ∫|Δp(y)|dy over the height of the door",
            "J = ρ_j·b·v_0²",
            "v_r = √(k·F/(ρ_j·b))",
            "L = 3600·b·B·v_0",
        ),
        assumptions=(
            "The air on each side is still but for the stack difference and the wind pressure that are given.",
            (
                "The jet leaves the nozzle at one velocity over its whole thickness, and it is the momentum at the "
                "nozzle that is set against the force."
            ),
            "The densities follow the ideal gas law at the standard pressure of the atmosphere.",
            "The curtain blows down the whole width of the door.",
        ),
        limitations=(
            (
                "This is a momentum balance of our own, not a method of a standard. It says what the jet has to "
                "carry, not how much air still crosses the door, which only a test or a flow calculation gives."
            ),
            (
                "A curtain that really seals needs a momentum well above the bare balance, because the jet spreads, "
                "bends and mixes on its way down. The multiple is left as an input, to be taken from the data of the "
                "machine."
            ),
            (
                "The angle of the jet is not in this. A curtain blown at an angle into the wind holds more than one "
                "blown straight down, which the multiple has to cover."
            ),
            (
                "The stack difference is worked out from the two temperatures alone. Where a fan or a shaft "
                "pressurises the room, that pressure goes in as the wind pressure."
            ),
            (
                "A door that is open for a long time cools the room near it however good the curtain is; the heat "
                "that is lost is worked out by mechanical/N-2003 and mechanical/N-3204."
            ),
        ),
        sources=(
            own(
                "Momentum balance of an air curtain over a doorway",
                "The stack and wind force on the opening set against the momentum flux of the jet, worked out from first principles.",
            ),
        ),
        related=(
            "mechanical/N-6108",
            "mechanical/N-3204",
            "mechanical/N-2003",
            "mechanical/N-6003",
        ),
        formula=_formula,
    )
)
