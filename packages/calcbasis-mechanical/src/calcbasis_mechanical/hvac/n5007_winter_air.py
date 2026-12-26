"""mechanical/N-5007 — winter air conditioning: mixing, heating and humidifying."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    NPTEL_EVAPORATIVE,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    enthalpy,
    humidity_from,
    relative_humidity,
    saturated_humidity,
    scope_error,
    share,
)

CALC_ID = "mechanical/N-5007"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    ti, wi = humidity_from(CALC_ID, v, "room_", pressure)
    to, wo = humidity_from(CALC_ID, v, "outdoor_", pressure)
    flow, x = v["supply_flow"], v["fresh_share"]
    ts = ti + v["sensible_loss"] / (flow * (1.006 + 1.86 * wi))
    if ts > 90.0:
        raise scope_error(CALC_ID, "the supply air would be hotter than 90 °C.", "Take a larger flow of supply air.")
    wm = x * wo + (1.0 - x) * wi
    hm = x * enthalpy(to, wo) + (1.0 - x) * enthalpy(ti, wi)
    tm = (hm - 2501.0 * wm) / (1.006 + 1.86 * wm)
    if wm > saturated_humidity(tm, pressure) * (1.0 + 1e-9):
        ctx.warn("fog", "The mixture of fresh and return air would form fog: preheat the fresh air.")
    ws = wi + v["moisture_loss"] / 3600.0 / flow
    if ws < wm - 1e-12:
        ctx.warn("no_humidifying", "The mixture is already more humid than needed, so no water is added.")
    ws = max(ws, wm)
    if ws > saturated_humidity(ts, pressure):
        raise scope_error(CALC_ID, "the supply air cannot hold so much water.", "Take a larger flow of supply air.")
    steam = v["humidifier"] == "steam"
    source = v["humidifier_temperature"]
    if source is None:
        source = 100.0 if steam else 10.0
    if steam and source < 100.0 or not steam and source > 100.0:
        raise scope_error(CALC_ID, "steam has at least 100 °C and water at most 100 °C here.", "Check the humidifier.")
    added = flow * (ws - wm)
    heat = flow * (enthalpy(ts, ws) - hm) - added * (2501.0 + 1.86 * source if steam else 4.186 * source)
    ha = hm + heat / flow
    return {
        "supply_temperature": ts,
        "supply_humidity": ws,
        "supply_relative_humidity": relative_humidity(ts, ws, pressure),
        "mixed_temperature": tm,
        "mixed_humidity": wm,
        "heated_temperature": (ha - 2501.0 * wm) / (1.006 + 1.86 * wm),
        "heating_load": heat,
        "water_added": 3600.0 * added,
        "fresh_air_load": x * flow * (enthalpy(ti, wi) - enthalpy(to, wo)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Air conditioning in winter: heating coil and humidifier",
        version="1.0.0",
        summary=(
            "Winter operation of an all-air system: the supply air that covers the heat loss and the dryness of a "
            "room, the mixture of return and fresh air, the load of the heating coil and the water or steam for "
            "the humidifier."
        ),
        keywords=(
            "winter air conditioning",
            "heating coil load",
            "humidifier capacity",
            "humidification in winter",
            "preheat fresh air",
            "supply air temperature heating",
            "冬季空调过程",
            "加热量",
            "加湿量",
            "新风加热",
            "冬季送风状态",
        ),
        inputs=(
            *air_inputs("room_", "air in the room", "_i"),
            *air_inputs("outdoor_", "outdoor air", "_o"),
            Param(
                "sensible_loss",
                "Sensible heat that the room loses.",
                unit="kW",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moisture_loss",
                "Water vapour that the supply air has to add to the room; 0 when people make up for the losses.",
                unit="kg/h",
                symbol="m_w",
                hard_min=0.0,
                default=0.0,
                default_reason="no demand of its own",
            ),
            Param(
                "supply_flow",
                "Mass flow of the supply air (dry air).",
                unit="kg/s",
                symbol="m_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            share("fresh_share", "Share of fresh air in the supply air.", "x_o"),
            Param(
                "humidifier",
                "steam: dry steam is blown in. water: water evaporates in the air, from a washer or wet pads.",
                kind="choice",
                choices=("steam", "water"),
                default="steam",
                default_reason="usual where people stay, for hygiene",
            ),
            Param(
                "humidifier_temperature",
                "Temperature of the steam or of the water; 100 °C steam or 10 °C water if left out.",
                unit="degC",
                symbol="t_wg",
                hard_min=0.0,
                hard_max=250.0,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("supply_temperature", "Temperature of the supply air.", "degC", "t_s"),
            Output("supply_humidity", "Water in the supply air, kg per kg of dry air.", "1", "W_s"),
            Output("supply_relative_humidity", "Relative humidity of the supply air.", "1", "φ_s"),
            Output("mixed_temperature", "Temperature of the mixed air.", "degC", "t_m"),
            Output("mixed_humidity", "Water in the mixed air, kg per kg of dry air.", "1", "W_m"),
            Output("heated_temperature", "Temperature behind the heating coil, before the humidifier.", "degC", "t_a"),
            Output("heating_load", "Load of the heating coil.", "kW", "Q_h"),
            Output("water_added", "Water or steam for the humidifier.", "kg/h", "m_h"),
            Output("fresh_air_load", "Heat to bring the fresh air to the state of the room.", "kW", "Q_o"),
        ),
        formulas=(
            "t_s = t_i + Q_s/[m_s·(1.006 + 1.86·W_i)]",
            "W_s = max(W_i + m_w/m_s, W_m)",
            "W_m = x_o·W_o + (1 − x_o)·W_i, h_m = x_o·h_o + (1 − x_o)·h_i",
            "m_h = m_s·(W_s − W_m)",
            "h_v = 2501 + 1.86·t_w (steam), h_v = 4.186·t_w (water)",
            "Q_h = m_s·(h_s − h_m) − m_h·h_v",
            "h_a = h_m + Q_h/m_s, t_a = (h_a − 2501·W_m)/(1.006 + 1.86·W_m)",
            "Q_o = x_o·m_s·(h_i − h_o)",
        ),
        assumptions=(
            "The coil heats the mixed air before the humidifier.",
            "All water put in evaporates. Heat of the fan and losses of the ducts are left out.",
        ),
        limitations=(
            (
                "When the mixture is more humid than the supply air must be, no water is added and the room becomes "
                "more humid; a warning says so."
            ),
            "Mixing very cold with humid air can make fog or ice: then preheat the fresh air. A warning appears.",
            "Warm supply air from the ceiling stays under it when it is much warmer than the room.",
        ),
        sources=(
            NPTEL_EVAPORATIVE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-5001",
            "mechanical/N-5004",
            "mechanical/D-1007",
            "mechanical/D-1010",
        ),
        formula=_formula,
    )
)
