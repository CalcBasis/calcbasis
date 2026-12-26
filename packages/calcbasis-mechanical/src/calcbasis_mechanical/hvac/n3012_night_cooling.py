"""mechanical/N-3012 — cold a building stores from night air."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-3012"


def _formula(v, ctx):
    area, flow = v["floor_area"], v["flow"]
    capacity = v["capacity"] * area
    carried = v["density"] * v["specific_heat"] * flow / 3600.0
    constant = capacity / (3600.0 * carried)
    start, night = v["start_temperature"], v["night_temperature"]
    end = night + (start - night) * math.exp(-v["hours"] / constant)
    stored = capacity * (start - end) / 3600.0
    if start <= night:
        ctx.warn(
            "no_cold_to_store",
            "The air outside is no colder than the mass, so the night air stores no cold.",
        )
    limit = v["morning_temperature"]
    if limit is not None and end < limit:
        ctx.warn(
            "too_cold_by_morning",
            "The mass comes below the temperature that was set for the morning, so the ventilation should be "
            "stopped earlier or run with less air.",
        )
    out = {
        "end_temperature": end,
        "stored_cold": stored,
        "stored_per_area": stored / area,
        "time_constant": constant,
        "mean_power": stored / v["hours"],
        "temperature_drop": start - end,
        "air_changes": flow / (area * 3.0),
        "flow_capacity": carried,
    }
    gain = v["day_gain"]
    if gain is not None and gain > 0.0:
        out["day_share"] = stored / gain
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Night ventilation of a building: the cold its mass stores and what it saves the next day",
        version="1.0.0",
        summary=(
            "Cold that the mass of a building takes up when outdoor air is blown through it at night, with the "
            "lumped capacity model: the mass and the air approach each other along an exponential with a time "
            "constant that follows from the heat capacity that is reached and the flow, which gives the "
            "temperature the mass reaches by morning, the cold that is stored and the share of the next day that "
            "it covers."
        ),
        keywords=(
            "night ventilation",
            "night cooling",
            "free cooling with night air",
            "thermal mass of a building",
            "lumped capacity model",
            "夜间通风",
            "夜间蓄冷",
            "夜间通风蓄冷量",
            "建筑蓄热体",
            "集总热容模型",
        ),
        inputs=(
            Param(
                "floor_area",
                "Floor area of the space that is ventilated.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "capacity",
                "Heat capacity of the mass that the night air reaches, per m² of floor. About 60 kJ/(m²·K) for a light building, 150 for a medium one with an exposed concrete slab, 250 for a heavy one.",
                unit="kJ/(m**2*K)",
                symbol="c_A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
                default=150.0,
                default_reason="a medium building with an exposed slab",
            ),
            Param(
                "flow",
                "Air that is blown through at night.",
                unit="m**3/h",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e7,
            ),
            Param(
                "hours",
                "How long the night ventilation runs.",
                unit="h",
                symbol="θ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=24.0,
                default=8.0,
                default_reason="a night from 10 pm to 6 am",
            ),
            Param(
                "start_temperature",
                "Temperature the mass is at when the ventilation starts.",
                unit="degC",
                symbol="t_0",
                hard_min=10.0,
                hard_max=45.0,
                default=27.0,
                default_reason="the end of a warm day",
            ),
            Param(
                "night_temperature",
                "Mean temperature of the air outside over the night.",
                unit="degC",
                symbol="t_n",
                hard_min=-10.0,
                hard_max=35.0,
                default=20.0,
                default_reason="a summer night",
            ),
            Param(
                "morning_temperature",
                "Lowest temperature the mass is allowed to reach, so that the morning is not cold. Leave it out not to check it.",
                unit="degC",
                symbol="t_m",
                hard_min=10.0,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "day_gain",
                "Heat the space takes up the next day, to report the share of it that the stored cold covers. Leave it out not to report it.",
                unit="kW*h",
                symbol="Q_d",
                hard_min=0.0,
                hard_max=1e6,
                required=False,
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
            Output("end_temperature", "Temperature the mass reaches by the morning.", "degC", "t_e"),
            Output("stored_cold", "Cold the mass has taken up over the night.", "kW*h", "Q_s"),
            Output("stored_per_area", "That cold per m² of floor.", "kW*h/m**2", "q_s"),
            Output("time_constant", "Time the mass and the air take to close 63 % of the gap between them.", "h", "τ"),
            Output("mean_power", "Mean rate the cold is stored at.", "kW", "P"),
            Output("temperature_drop", "How far the mass has come down.", "K", "Δt"),
            Output("day_share", "Share of the heat of the next day that the stored cold covers.", "1", "x"),
            Output(
                "air_changes",
                "The night air in air changes an hour, with the volume read as the floor area times 3 m.",
                "1/h",
                "N",
            ),
            Output("flow_capacity", "Heat the air carries for every degree.", "kW/K", "C_L"),
        ),
        formulas=(
            "C_L = ρ·c_p·L/3600, C = c_A·A",
            "τ = C/(3600·C_L)",
            "t_e = t_n + (t_0 − t_n)·exp(−θ/τ)",
            "Q_s = C·(t_0 − t_e)/3600",
        ),
        assumptions=(
            (
                "The mass that the air reaches is one lump at one temperature, which is what the capacity per m² "
                "stands for."
            ),
            ("The air leaves at the temperature of the mass, so all the heat the air carries comes out of the mass."),
            "The air outside stays at its mean over the night.",
            "Nothing else warms the space over the night.",
        ),
        limitations=(
            (
                "The heat capacity that is reached is not the capacity of the whole structure. Only the first 50 to "
                "100 mm of a heavy slab follow a night cycle, which is what the usual values stand for. A false "
                "ceiling or a carpet cuts it to almost nothing."
            ),
            (
                "The lumped model makes the mass come down faster than it really does, because the surface has to "
                "carry the heat out of the slab. With a large flow the surface, not the air, is what limits the "
                "store."
            ),
            (
                "The cold that is stored is of use the next day only where the space is allowed to float up again. A "
                "room held at one temperature all day takes it all in the morning."
            ),
            (
                "The fan uses power all night. Night ventilation pays only where that power is much smaller than the "
                "cooling it saves."
            ),
        ),
        sources=(
            own(
                "Night ventilation with a lumped heat capacity",
                "The air carries heat out of one lump of mass, so the mass and the air approach each other along an exponential whose time constant is the capacity divided by what the air carries for each degree.",
            ),
        ),
        related=(
            "mechanical/N-3001",
            "mechanical/N-8403",
            "mechanical/N-2110",
            "mechanical/N-5210",
        ),
        formula=_formula,
    )
)
