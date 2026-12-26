"""mechanical/N-7013 — unit heaters: output, number, throw."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MEASURES_UNIT_HEATER

CALC_ID = "mechanical/N-7013"


def _formula(v, ctx):
    medium, entering = v["medium_temperature"], v["entering_temperature"]
    if medium <= entering:
        raise CalcError(
            "out_of_scope",
            "The medium is not warmer than the air going in, so the heater gives nothing off.",
            hint="Give a mean medium temperature above the air that reaches the heater.",
        )
    if medium <= 15.0:
        raise CalcError(
            "out_of_scope",
            "The medium is not warmer than the 15 °C the rating is taken at.",
            hint="The correction of clause 2.8.10 holds only for a medium warmer than 15 °C.",
        )
    correction = (medium - entering) / (medium - 15.0)
    output = correction * v["rated_output"]
    flow = v["unit_flow"]
    rise = output / (v["density"] * v["specific_heat"] * flow / 3.6)
    supply = entering + rise
    for_load = math.ceil(v["heat_load"] / output)
    for_changes = math.ceil(1.5 * v["room_volume"] / flow)
    count = max(for_load, for_changes)
    if supply < 35.0:
        ctx.warn("cool_supply", "The air leaves under 35 °C, which clause 2.8.11 advises against.")
    if supply > 55.0:
        ctx.warn("hot_supply", "The air leaves over the 55 °C that clause 2.8.11 sets.")
    velocity = v["outlet_velocity"]
    low, high = (2.5, 3.5) if velocity <= 5.0 else (3.5, 4.0)
    return {
        "actual_output": output,
        "correction": correction,
        "units_for_load": for_load,
        "units_for_changes": for_changes,
        "unit_count": count,
        "air_changes": count * flow / v["room_volume"],
        "supply_temperature": supply,
        "temperature_rise": rise,
        "throw": 11.3 * velocity * v["outlet_diameter"],
        "height_minimum": low,
        "height_maximum": high,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Unit heaters: output at the air that reaches them, number, throw and supply temperature",
        version="1.0.0",
        summary=(
            "Small unit heaters of a hall after clauses 2.8.10 to 2.8.12 of the technical measures: the output "
            "corrected from the 15 °C the rating is taken at to the air that really reaches the heater, the "
            "number the load and the air changes ask for, the temperature the air leaves at and the throw of a "
            "heater that blows horizontally."
        ),
        keywords=(
            "unit heater",
            "air heater output correction",
            "throw of a unit heater",
            "air changes of unit heaters",
            "supply temperature of a unit heater",
            "暖风机",
            "供热量修正",
            "射程",
            "换气次数",
            "送风温度",
        ),
        inputs=(
            Param("heat_load", "Heat load of the hall.", unit="W", symbol="Q_r", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rated_output",
                "Rated output of one heater, taken with the air going in at 15 °C.",
                unit="W",
                symbol="Q_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "medium_temperature",
                "Mean temperature of the water or the steam in the heater.",
                unit="degC",
                symbol="t_p",
                hard_min=20.0,
                hard_max=180.0,
            ),
            Param(
                "entering_temperature",
                "Temperature of the air that really reaches the heater, which is the room temperature when it takes its air from the room.",
                unit="degC",
                symbol="t_n",
                hard_min=-20.0,
                hard_max=40.0,
                default=15.0,
                default_reason="the temperature the rating is taken at",
            ),
            Param(
                "unit_flow", "Air one heater moves.", unit="m**3/h", symbol="L", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "outlet_velocity",
                "Velocity at the outlet of the heater.",
                unit="m/s",
                symbol="V_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            Param(
                "outlet_diameter",
                "Equivalent diameter of the outlet.",
                unit="m",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "room_volume",
                "Volume of the hall, for the air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param(
                "specific_heat",
                "Specific heat of the air at constant pressure.",
                unit="kJ/(kg*K)",
                symbol="c_p",
                hard_min=0.9,
                hard_max=1.2,
                default=1.005,
                default_reason="dry air near room temperature",
            ),
        ),
        outputs=(
            Output("actual_output", "Output one heater gives at the air that reaches it.", "W", "Q"),
            Output("correction", "Output over the rated output.", "1", "k"),
            Output("units_for_load", "Heaters the load asks for.", "1", "n_q"),
            Output("units_for_changes", "Heaters the 1.5 air changes an hour of clause 2.8.11 ask for.", "1", "n_v"),
            Output("unit_count", "Heaters to put in: the larger of the two.", "1", "n"),
            Output("air_changes", "Air changes the heaters that are put in make.", "1/h", "n_a"),
            Output("supply_temperature", "Temperature the air leaves the heater at.", "degC", "t_s"),
            Output("temperature_rise", "Temperature the heater adds to the air.", "K", "Δt"),
            Output("throw", "Throw of a heater that blows horizontally.", "m", "X"),
            Output(
                "height_minimum", "Lowest mounting height clause 2.8.11 gives for this outlet velocity.", "m", "h_min"
            ),
            Output("height_maximum", "Highest mounting height it gives.", "m", "h_max"),
        ),
        formulas=(
            "Q/Q_m = (t_p − t_n)/(t_p − 15 °C)",
            "n_q = ceil(Q_r/Q)",
            "n_v = ceil(1.5·V/L)",
            "Δt = Q/(ρ·c_p·L/3600), t_s = t_n + Δt",
            "X = 11.3·V_o·D",
        ),
        assumptions=(
            (
                "The rating of the heater is taken with the air going in at 15 °C, as the clause says, and its output "
                "follows the difference to the temperature of the medium in a straight line."
            ),
            "The air a heater takes in is the air of the room, unless another temperature is given.",
            "The heaters of the hall are all of the same kind.",
        ),
        limitations=(
            (
                "The output follows the difference of the temperatures in a straight line, which holds near the "
                "rating. Far from it the real characteristic of the coil bends."
            ),
            (
                "The throw is an estimate for a heater that blows horizontally; the clause asks for the value of the "
                "maker where there is one."
            ),
            (
                "The jets have to meet each other in plan and make one circle of air in the hall, and the heaters "
                "should not sit along an outside wall. Where they blow straight down, the jets have to meet 2 m over "
                "the floor. None of that is checked here."
            ),
            (
                "The supply temperature should be at least 35 °C and not over 55 °C, which the result is checked "
                "against."
            ),
            "Large floor standing unit heaters follow clause 2.8.13 and not this calculation.",
        ),
        sources=(MEASURES_UNIT_HEATER,),
        related=(
            "mechanical/N-7001",
            "mechanical/N-7004",
            "mechanical/N-6001",
            "mechanical/N-2014",
        ),
        formula=_formula,
    )
)
