"""mechanical/N-5109 — two-stage evaporative cooling."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    MOLAR_RATIO,
    NPTEL_EVAPORATIVE,
    PRESSURE,
    air_inputs,
    air_pressure,
    enthalpy,
    humidity_from,
    missing,
    relative_humidity,
    saturated_humidity,
    scope_error,
    vapor_pressure,
    volume,
    wet_bulb,
)

CALC_ID = "mechanical/N-5109"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    to, wo = humidity_from(CALC_ID, v, "outdoor_", pressure)
    outdoor_wet = wet_bulb(to, wo, pressure)
    second = (v["secondary_temperature"], v["secondary_relative_humidity"])
    if any(x is not None for x in second):
        if any(x is None for x in second):
            raise missing(
                CALC_ID,
                "the wetted stream is not fully described.",
                "Give secondary_temperature and secondary_relative_humidity together.",
            )
        tx = v["secondary_temperature"]
        px = v["secondary_relative_humidity"] * vapor_pressure(tx)
        wx = MOLAR_RATIO * px / (pressure - px)
        limit = wet_bulb(tx, wx, pressure)
    else:
        limit = outdoor_wet
    if limit >= to:
        raise scope_error(
            CALC_ID, "the wetted stream is no colder than the air it should cool.", "The first stage cannot work."
        )
    t1 = to - v["indirect_effectiveness"] * (to - limit)
    first_wet = wet_bulb(t1, wo, pressure)
    t2 = t1 - v["direct_effectiveness"] * (t1 - first_wet)
    enter = enthalpy(t1, wo)
    w2 = (enter - 1.006 * t2) / (2501.0 + 1.86 * t2)
    saturated = saturated_humidity(t2, pressure)
    if w2 > saturated:
        w2 = saturated
        ctx.warn("saturated", "The air leaves saturated. The efficiency that was given cannot be reached.")
    out = {
        "first_temperature": t1,
        "supply_temperature": t2,
        "supply_humidity": w2,
        "supply_relative_humidity": min(1.0, relative_humidity(t2, w2, pressure)),
        "outdoor_wet_bulb": outdoor_wet,
        "first_wet_bulb": first_wet,
        "limit_temperature": limit,
        "indirect_drop": to - t1,
        "direct_drop": t1 - t2,
        "drop": to - t2,
        "below_wet_bulb": outdoor_wet - t2,
        "moisture_added": w2 - wo,
        "supply_enthalpy": enthalpy(t2, w2),
    }
    if out["below_wet_bulb"] <= 0.0:
        ctx.warn(
            "no_gain", "The supply air does not reach below the wet bulb point of the outdoor air. One stage would do."
        )
    if v["air_flow"] is not None:
        mass = v["air_flow"] / 3600.0 / volume(to, wo, pressure)
        out["water"] = 3600.0 * mass * (w2 - wo)
        if v["room_temperature"] is not None:
            out["cooling"] = mass * 1.006 * (v["room_temperature"] - t2)
    if v["room_temperature"] is not None and v["room_temperature"] <= t2:
        ctx.warn("warm_supply", "The air leaves no colder than the room. It cannot cool the room.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two-stage evaporative cooler: indirect stage, direct stage and the supply state",
        version="1.0.1",
        summary=(
            "Air that leaves a two-stage evaporative cooler, where the first stage cools it sensibly against a "
            "wetted stream and the second wets it, with the temperature below the wet bulb point of the outdoor "
            "air that this reaches."
        ),
        keywords=(
            "two-stage evaporative cooling",
            "indirect evaporative cooling",
            "indirect direct cooler",
            "IDEC",
            "wet bulb depression",
            "below wet bulb cooling",
            "两级蒸发冷却",
            "间接蒸发冷却",
            "间接加直接",
            "露点冷却",
            "湿球温度以下",
        ),
        inputs=(
            *air_inputs(
                "outdoor_", "outdoor air, which is also the air of the wetted stream unless another one is given", "_o"
            ),
            Param(
                "indirect_effectiveness",
                "Effectiveness of the first, indirect stage: how far it takes the air towards the wet bulb temperature of the wetted stream. 0.5 to 0.8 for a plate exchanger.",
                symbol="ε_i",
                hard_min=0.05,
                hard_max=1.0,
                default=0.65,
                default_reason="a usual plate exchanger",
            ),
            Param(
                "direct_effectiveness",
                "Saturation efficiency of the second, direct stage.",
                symbol="ε_d",
                hard_min=0.05,
                hard_max=1.0,
                default=0.85,
                default_reason="a good wetted pad",
            ),
            Param(
                "secondary_temperature",
                "Temperature of the stream that is wetted in the first stage, where it is not the outdoor air: room exhaust air, for instance.",
                unit="degC",
                symbol="t_x",
                hard_min=-20.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "secondary_relative_humidity",
                "Relative humidity of that stream.",
                symbol="φ_x",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
            Param(
                "air_flow",
                "Air through the cooler, for the water it uses and the cooling it gives.",
                unit="m**3/h",
                symbol="V",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "room_temperature",
                "Temperature in the room, to see how far the supply air is below it.",
                unit="degC",
                symbol="t_i",
                hard_min=5.0,
                hard_max=45.0,
                required=False,
            ),
        ),
        outputs=(
            Output("first_temperature", "Temperature after the indirect stage.", "degC", "t_1"),
            Output("supply_temperature", "Temperature of the air that leaves.", "degC", "t_2"),
            Output("supply_humidity", "Humidity ratio of the air that leaves.", "kg/kg", "W_2"),
            Output("supply_relative_humidity", "Relative humidity of the air that leaves.", "1", "φ_2"),
            Output("outdoor_wet_bulb", "Wet bulb temperature of the outdoor air.", "degC", "t_wo"),
            Output("first_wet_bulb", "Wet bulb temperature of the air after the indirect stage.", "degC", "t_w1"),
            Output(
                "limit_temperature",
                "Wet bulb temperature of the wetted stream, the lowest the first stage can reach.",
                "degC",
                "t_wx",
            ),
            Output("indirect_drop", "Cooling of the first stage.", "delta_degC", "Δt_i"),
            Output("direct_drop", "Cooling of the second stage.", "delta_degC", "Δt_d"),
            Output("drop", "Cooling in all.", "delta_degC", "Δt"),
            Output(
                "below_wet_bulb",
                "How far the supply air lies below the wet bulb temperature of the outdoor air.",
                "delta_degC",
                "Δt_w",
            ),
            Output(
                "moisture_added",
                "Water the air takes up per kg of dry air. Only the second stage adds any.",
                "kg/kg",
                "ΔW",
            ),
            Output("water", "Water the second stage evaporates.", "kg/h", "m_w"),
            Output("cooling", "Sensible cooling the air carries into the room.", "kW", "Q_s"),
            Output("supply_enthalpy", "Enthalpy of the air that leaves.", "kJ/kg", "h_2"),
        ),
        formulas=(
            "t_1 = t_o − ε_i·(t_o − t_wx), at the humidity of the outdoor air",
            "t_2 = t_1 − ε_d·(t_1 − t_w1)",
            "The second stage keeps the enthalpy, so W_2 follows from h_1 at t_2",
            "Δt_w = t_wo − t_2, which is positive when the cooler beats a single stage",
            "Q_s = 1.006·m_s·(t_i − t_2), with the temperature of the room t_i",
        ),
        assumptions=(
            "The first stage adds no water to the supply air, as the lecture says of an indirect stage.",
            (
                "The water of the first stage is fed at the wet bulb temperature of the wetted stream, so that stream "
                "cannot be taken below it."
            ),
            "The second stage keeps the enthalpy.",
            "No heat leaks into the cooler.",
        ),
        limitations=(
            (
                "The effectiveness of the indirect stage is taken against the wet bulb temperature of the wetted "
                "stream, which is the best that stage can do. A real plate exchanger with a limited wetted flow does "
                "less."
            ),
            (
                "The air and the water that the wetted stream itself uses are not worked out here. That stream is "
                "often a part of the supply air or the exhaust air of the room."
            ),
            (
                "The supply air still carries the water of the second stage into the room. Where even that is too "
                "much, only the indirect stage should be used."
            ),
            "Pressure drop, fan heat and the heat the exchanger picks up are not in the balance.",
        ),
        sources=(NPTEL_EVAPORATIVE,),
        related=(
            "mechanical/N-5107",
            "mechanical/N-5004",
            "mechanical/N-5001",
            "mechanical/N-9001",
            "mechanical/N-2110",
        ),
        formula=_formula,
    )
)
