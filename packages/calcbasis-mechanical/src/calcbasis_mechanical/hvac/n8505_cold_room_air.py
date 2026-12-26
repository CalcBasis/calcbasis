"""mechanical/N-8505 — heat of ventilation and open doors of cold rooms."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    GRAVITY,
    MOLAR_RATIO,
    PRESSURE,
    PSYCHROLIB,
    air_pressure,
    enthalpy,
    missing,
    own,
    scope_error,
    share,
    vapor_pressure,
    volume,
)

CALC_ID = "mechanical/N-8505"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    room, outside = v["room_temperature"], v["outside_temperature"]
    if outside <= room:
        raise scope_error(CALC_ID, "the air outside is not warmer than the room.", "The method is for cold rooms.")
    states = []
    for t, humidity in ((room, v["room_humidity"]), (outside, v["outside_humidity"])):
        p = humidity * vapor_pressure(t)
        w = MOLAR_RATIO * p / (pressure - p)
        states.append((w, enthalpy(t, w), volume(t, w, pressure)))
    (w_room, h_room, v_room), (w_out, h_out, v_out) = states
    gain = h_out - h_room
    if gain <= 0.0:
        raise scope_error(CALC_ID, "the air outside has less enthalpy than the room.", "Check the humidities.")
    heavy, light = (1.0 + w_room) / v_room, (1.0 + w_out) / v_out
    out = {"enthalpy_difference": gain, "density_difference": heavy - light}
    if v["air_changes"] > 0.0 and v["room_volume"] is None:
        raise missing(CALC_ID, "the air changes need the volume of the room.", "Give room_volume.")
    fresh = v["air_changes"] * (v["room_volume"] or 0.0) / (86400.0 * v_out)
    if (v["door_width"] is None) != (v["door_height"] is None):
        raise missing(CALC_ID, "the size of the door is incomplete.", "Give door_width and door_height.")
    through = 0.0
    if v["door_width"] is not None:
        height, middle = v["door_height"], 0.5 * (heavy + light)
        speed = math.sqrt(GRAVITY * height * (heavy - light) / middle)
        flow = (1.0 - v["protection"]) * v["discharge"] / 3.0 * v["door_width"] * height * speed
        out["door_flow"] = flow
        out["open_door_heat"] = flow / v_out * gain
        through = v["open_share"] * flow / v_out
    elif v["open_share"] > 0.0:
        raise missing(CALC_ID, "the door has no size.", "Give door_width and door_height.")
    out["ventilation_heat"] = fresh * gain
    out["door_heat"] = through * gain
    out["heat"] = (fresh + through) * gain
    out["water"] = 86400.0 * (fresh + through) * (w_out - w_room)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold room: heat of ventilation air and of open doors",
        version="1.0.0",
        summary=(
            "Heat and moisture that fresh air and air through an open door bring into a cold room, from the state "
            "of the air on both sides, the air changes and the time that the door is open."
        ),
        keywords=(
            "cold room infiltration",
            "door opening load",
            "air exchange through a doorway",
            "cold store ventilation",
            "air curtain",
            "frost on evaporators",
            "冷库开门热量",
            "冷库通风换气",
            "开门冷负荷",
            "门洞换气",
            "空气幕",
            "结霜量",
        ),
        inputs=(
            Param(
                "room_temperature",
                "Temperature of the cold room.",
                unit="degC",
                symbol="t_r",
                hard_min=-60.0,
                hard_max=25.0,
            ),
            share(
                "room_humidity",
                "Relative humidity in the room.",
                "φ_r",
                default=0.9,
                default_reason="usual in cold rooms",
            ),
            Param(
                "outside_temperature",
                "Temperature of the air outside the door.",
                unit="degC",
                symbol="t_o",
                hard_min=-30.0,
                hard_max=50.0,
            ),
            share("outside_humidity", "Relative humidity outside the door.", "φ_o"),
            Param(
                "room_volume",
                "Volume of the room, for the ventilation.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "air_changes",
                "Fresh air of the room, in room volumes per day.",
                unit="1/day",
                symbol="n_a",
                hard_min=0.0,
                default=0.0,
                default_reason="no ventilation",
            ),
            Param(
                "door_width",
                "Width of the door.",
                unit="m",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "door_height",
                "Height of the door.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "open_share",
                "Share of the time in which the door is open.",
                symbol="D_t",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="door closed",
            ),
            Param(
                "protection",
                "Share of the exchange that an air curtain or strip curtain keeps back.",
                symbol="E",
                hard_min=0.0,
                hard_max=0.98,
                default=0.0,
                default_reason="no protection",
            ),
            Param(
                "discharge",
                "Discharge coefficient of the doorway.",
                symbol="C_d",
                hard_min=0.3,
                hard_max=1.0,
                default=0.65,
                default_reason="usual for openings with sharp edges",
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("heat", "Mean heat of ventilation and door.", "kW", "Q"),
            Output("ventilation_heat", "Heat of the ventilation air.", "kW", "Q_v"),
            Output("door_heat", "Mean heat through the door.", "kW", "Q_d"),
            Output("open_door_heat", "Heat while the door is open.", "kW", "Q_o"),
            Output("door_flow", "Air that enters while the door is open.", "m**3/s", "V_d"),
            Output("water", "Water that the air leaves in the room.", "kg/day", "M_w"),
            Output("enthalpy_difference", "Enthalpy of the outside air less that of the room air.", "kJ/kg", "Δh"),
            Output("density_difference", "Density of the room air less that of the outside air.", "kg/m**3", "Δρ"),
        ),
        formulas=(
            "Δh = h_o − h_r",
            "V_d = (1 − E)·C_d/3·W·H·√(g·H·Δρ/ρ_m), ρ_m = (ρ_o + ρ_r)/2",
            "G_o = V_d/v_o",
            "Q_o = G_o·Δh",
            "Q_d = D_t·Q_o",
            "Q_v = n_a·V_r·Δh/(86400·v_o)",
            "Q = Q_v + Q_d",
            "M_w = 86400·(Q/Δh)·(w_o − w_r)",
        ),
        assumptions=(
            (
                "The air on both sides is at rest. Cold air flows out below and warm air flows in above, with the "
                "neutral level at half height."
            ),
            "The room stays at its temperature, and the air that comes in is replaced in full.",
            "v is the volume per kg of dry air. The pressure is that of the site.",
        ),
        limitations=(
            (
                "When a door is open only for seconds, or when a truck stands in it, less air is exchanged. A long "
                "opening warms a small room, which lowers the flow."
            ),
            (
                "A difference of pressure, wind or a second open door can bring much more air than the difference in "
                "density."
            ),
            ("The water leaves as frost below 0 °C. Its heat of fusion, 334 kJ per kg of water, is not in the heat."),
            "The heat of the fan in the ventilation system and that of defrosting come on top.",
        ),
        sources=(
            PSYCHROLIB,
            own(
                "Exchange through a doorway by the difference in density",
                "Velocity C_d·√(2·g·y·Δρ/ρ) at the distance y from the neutral level, integrated over the upper half of the door.",
            ),
        ),
        related=(
            "mechanical/N-8501",
            "mechanical/N-8504",
        ),
        formula=_formula,
    )
)
