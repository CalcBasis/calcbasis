"""mechanical/N-5207 — fresh air that removes the moisture of a room."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    MOLAR_RATIO,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    condensation_temperature,
    enthalpy,
    humidity_from,
    own,
    scope_error,
    volume,
)

CALC_ID = "mechanical/N-5207"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    ti, wi = humidity_from(CALC_ID, v, "room_", pressure)
    to, wo = humidity_from(CALC_ID, v, "outdoor_", pressure)
    flow = v["air_flow"] / 3600.0 / volume(ti, wi, pressure)
    ws = wi - v["moisture_load"] / 3600.0 / flow
    if ws <= 1e-5:
        raise scope_error(CALC_ID, "even dry air would not take up the moisture.", "Take more fresh air.")
    dew = condensation_temperature(pressure * ws / (MOLAR_RATIO + ws))
    share_out = v["outlet_relative_humidity"]
    tc = condensation_temperature(pressure * ws / (MOLAR_RATIO + ws) / share_out)
    if dew < 0.0:
        ctx.warn("frost", "The dew point is below 0 °C: a coil with water cannot reach it.")
    if ws >= wo or tc >= to:
        raise scope_error(
            CALC_ID, "the outdoor air is dry or cold enough without the coil.", "No dehumidification is needed."
        )
    return {
        "supply_humidity": ws,
        "supply_dew_point": dew,
        "coil_temperature": tc,
        "mass_flow": flow,
        "coil_load": flow * (enthalpy(to, wo) - enthalpy(tc, ws)),
        "condensate": 3600.0 * flow * (wo - ws),
        "sensible_cooling": flow * (1.006 + 1.86 * ws) * (ti - tc),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Dedicated outdoor air system: dew point of the supply air",
        version="1.0.0",
        summary=(
            "Humidity and dew point that fresh air must have to take up the whole moisture of a room, the "
            "temperature of the coil outlet, the load of the coil and the sensible cooling that the dry air "
            "brings along."
        ),
        keywords=(
            "dedicated outdoor air system",
            "DOAS supply dew point",
            "independent humidity control",
            "fresh air dehumidification",
            "dry cooling with radiant ceiling",
            "温湿度独立控制",
            "新风送风露点",
            "新风除湿",
            "新风机组冷量",
            "送风含湿量",
        ),
        inputs=(
            *air_inputs("room_", "air in the room", "_i"),
            *air_inputs("outdoor_", "outdoor air", "_o"),
            Param(
                "moisture_load",
                "Water vapour released in the room.",
                unit="kg/h",
                symbol="m_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_flow",
                "Volume flow of the fresh air, at the state of the room.",
                unit="m**3/h",
                symbol="V_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_relative_humidity",
                "Relative humidity behind the coil. Between 0 and 1.",
                symbol="φ_c",
                hard_min=0.5,
                hard_max=1.0,
                default=1.0,
                default_reason="saturated, which gives the lowest temperature needed",
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("supply_humidity", "Water that the supply air may carry, kg per kg of dry air.", "1", "W_s"),
            Output("supply_dew_point", "Dew point of the supply air.", "degC", "t_dp"),
            Output("coil_temperature", "Temperature of the air behind the coil.", "degC", "t_c"),
            Output("mass_flow", "Mass flow of the fresh air (dry air).", "kg/s", "m_f"),
            Output("coil_load", "Load of the cooling coil.", "kW", "Q_c"),
            Output("condensate", "Water that the coil takes out.", "kg/h", "m_k"),
            Output("sensible_cooling", "Sensible cooling of the room by this air, without reheat.", "kW", "Q_a"),
        ),
        formulas=(
            "m_f = V_f/v_i",
            "W_s = W_i − m_w/m_f",
            "W_sat(t_dp) = W_s",
            "φ(t_c, W_s) = φ_c",
            "Q_c = m_f·(h_o − h_c)",
            "m_k = m_f·(W_o − W_s)",
            "Q_a = m_f·(1.006 + 1.86·W_s)·(t_i − t_c)",
        ),
        assumptions=(
            (
                "The fresh air alone removes the moisture; other equipment removes the rest of the sensible heat and "
                "stays dry."
            ),
            "The enthalpy of the condensate is left out of the coil load.",
        ),
        limitations=(
            "Air that leaks in brings moisture that has to be part of the load.",
            "Dew points of a few degrees need colder water or a desiccant wheel, see mechanical/D-4601.",
            "Dry terminals need surfaces warmer than the dew point of the room, see mechanical/N-7011.",
        ),
        sources=(
            own("Water balance of the room", "The moisture of the room is the flow times the difference of humidity."),
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-5001",
            "mechanical/N-5003",
            "mechanical/N-7011",
            "mechanical/D-4601",
        ),
        formula=_formula,
    )
)
