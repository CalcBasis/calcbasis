"""mechanical/N-5107 — direct evaporative cooling."""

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

CALC_ID = "mechanical/N-5107"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    to, wo = humidity_from(CALC_ID, v, "outdoor_", pressure)
    wet = wet_bulb(to, wo, pressure)
    possible = to - wet
    ts = to - v["effectiveness"] * possible
    enter = enthalpy(to, wo)
    ws = (enter - 1.006 * ts) / (2501.0 + 1.86 * ts)
    saturated = saturated_humidity(ts, pressure)
    if ws > saturated:
        ws = saturated
        ctx.warn("saturated", "The air leaves saturated. The efficiency that was given cannot be reached.")
    out = {
        "supply_temperature": ts,
        "supply_humidity": ws,
        "supply_relative_humidity": min(1.0, relative_humidity(ts, ws, pressure)),
        "wet_bulb": wet,
        "drop": to - ts,
        "possible_drop": possible,
        "moisture_added": ws - wo,
        "supply_enthalpy": enthalpy(ts, ws),
    }
    if possible < 2.0:
        ctx.warn(
            "humid_air", "The air is within 2 K of its wet bulb temperature. An evaporative cooler is of little use."
        )
    room = (v["room_temperature"], v["room_relative_humidity"])
    if any(x is not None for x in room):
        if any(x is None for x in room):
            raise missing(
                CALC_ID, "the room is not fully described.", "Give room_temperature and room_relative_humidity."
            )
        ti = v["room_temperature"]
        p_room = v["room_relative_humidity"] * vapor_pressure(ti)
        wi = MOLAR_RATIO * p_room / (pressure - p_room)
        out["room_enthalpy"] = enthalpy(ti, wi)
        if ti <= ts:
            ctx.warn("warm_supply", "The air leaves the cooler no colder than the room. It cannot cool the room.")
        if v["room_load"] is not None:
            lift = out["room_enthalpy"] - out["supply_enthalpy"]
            if lift <= 0.0:
                raise scope_error(
                    CALC_ID, "the air that leaves is no cooler in enthalpy than the room.", "It carries no load."
                )
            mass = v["room_load"] / lift
            out["supply_flow"] = 3600.0 * mass * volume(ts, ws, pressure)
    if v["air_flow"] is not None:
        mass = v["air_flow"] / 3600.0 / volume(to, wo, pressure)
        out["water"] = 3600.0 * mass * (ws - wo)
        out["cooling"] = mass * 1.006 * (to - ts)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Direct evaporative cooler: supply state, saturation efficiency and the water it uses",
        version="1.0.1",
        summary=(
            "State of the air that leaves a direct evaporative cooler at a given saturation efficiency, the water "
            "it evaporates and the cooling it gives, with the air a room needs when it is cooled this way."
        ),
        keywords=(
            "direct evaporative cooling",
            "saturation efficiency",
            "air washer",
            "adiabatic humidification",
            "desert cooler",
            "evaporative cooler supply air",
            "直接蒸发冷却",
            "饱和效率",
            "喷淋室",
            "等焓加湿",
            "湿膜加湿",
            "蒸发冷却送风",
        ),
        inputs=(
            *air_inputs("outdoor_", "air that enters the cooler", "_o"),
            Param(
                "effectiveness",
                "Saturation efficiency of the cooler: 0.5 for a simple drip type, 0.8 to 0.9 for a good spray pad or air washer.",
                symbol="ε",
                hard_min=0.05,
                hard_max=1.0,
                default=0.8,
                default_reason="a good wetted pad",
            ),
            PRESSURE,
            ALTITUDE,
            Param(
                "room_load",
                "Total load of the room, sensible and latent, for the air it needs.",
                unit="kW",
                symbol="Q_t",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "room_temperature",
                "Temperature in the room, for the air it needs.",
                unit="degC",
                symbol="t_i",
                hard_min=5.0,
                hard_max=45.0,
                required=False,
            ),
            Param(
                "room_relative_humidity",
                "Relative humidity in the room.",
                symbol="φ_i",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "air_flow",
                "Air through the cooler, for the water it uses and the cooling it gives.",
                unit="m**3/h",
                symbol="V",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("supply_temperature", "Temperature of the air that leaves.", "degC", "t_s"),
            Output("supply_humidity", "Humidity ratio of the air that leaves.", "kg/kg", "W_s"),
            Output("supply_relative_humidity", "Relative humidity of the air that leaves.", "1", "φ_s"),
            Output(
                "wet_bulb",
                "Wet bulb temperature of the air that enters, the lowest the cooler can reach.",
                "degC",
                "t_wb",
            ),
            Output("drop", "How far the air is cooled.", "delta_degC", "Δt"),
            Output("possible_drop", "How far it could be cooled at full saturation.", "delta_degC", "Δt_max"),
            Output("moisture_added", "Water the air takes up per kg of dry air.", "kg/kg", "ΔW"),
            Output("water", "Water the cooler evaporates.", "kg/h", "m_w"),
            Output("cooling", "Sensible cooling of the outdoor air down to the supply temperature.", "kW", "Q_s"),
            Output("supply_flow", "Air the room needs for its load.", "m**3/h", "V_s"),
            Output("supply_enthalpy", "Enthalpy of the air that leaves.", "kJ/kg", "h_s"),
            Output("room_enthalpy", "Enthalpy of the air in the room.", "kJ/kg", "h_i"),
        ),
        formulas=(
            "ε = (t_o − t_s)/(t_o − t_wb)",
            "t_s = t_o − ε·(t_o − t_wb)",
            "The enthalpy does not change, so W_s follows from h_o at t_s",
            "m_s = Q_t/(h_i − h_s)",
            "m_w = m_s·(W_s − W_o)",
            "Q_s = 1.006·m_s·(t_o − t_s)",
        ),
        assumptions=(
            (
                "The air takes up water without taking up heat, so the process follows the line of constant enthalpy; "
                "the water is fed at the wet bulb temperature of the air."
            ),
            "No heat leaks into the cooler from the surroundings.",
        ),
        limitations=(
            (
                "An evaporative cooler can never cool below the wet bulb temperature of the air that enters it. In a "
                "humid climate the cooling is small and the air that leaves is wet."
            ),
            (
                "The air that leaves is close to saturation at a high efficiency. The room then has to carry off the "
                "whole load with that wet air, which needs much more air than a cooling coil would."
            ),
            (
                "All the air is thrown away afterwards; this is a once through system. For one that keeps the "
                "moisture out of the room, use the indirect stage of mechanical/N-5109."
            ),
            (
                "The water that is carried over as drops, and the water that has to be bled off to keep the salts "
                "down, are not in the figure for the water used."
            ),
        ),
        sources=(NPTEL_EVAPORATIVE,),
        related=(
            "mechanical/N-5109",
            "mechanical/N-5004",
            "mechanical/N-5001",
            "mechanical/N-9001",
            "mechanical/N-5105",
        ),
        formula=_formula,
    )
)
