"""mechanical/N-5001 — supply air state and flow."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    NPTEL_AIR,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    coil_dew_point,
    enthalpy,
    humidity_from,
    one_of,
    relative_humidity,
    saturated_humidity,
    scope_error,
    volume,
)

CALC_ID = "mechanical/N-5001"


LATENT = 2501.0  # kJ/kg


def _latent(v) -> float:
    if v["latent_load"] is not None and v["moisture_load"] is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give the latent load or the moisture load, not both.",
            hint="Each follows from the other with 2501 kJ/kg.",
        )
    if v["moisture_load"] is not None:
        return v["moisture_load"] / 3600.0 * LATENT
    return v["latent_load"] or 0.0


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    ti, wi = humidity_from(CALC_ID, v, "room_", pressure)
    sensible, latent = v["sensible_load"], _latent(v)
    known = one_of(CALC_ID, v, ("supply_temperature", "temperature_difference"))
    ts = v[known] if known == "supply_temperature" else ti - v[known]
    if ts >= ti:
        raise scope_error(CALC_ID, "the supply air is not colder than the room.", "It could not remove heat.")
    flow = sensible / ((1.006 + 1.86 * wi) * (ti - ts))
    ws = wi - latent / (LATENT * flow)
    if ws < 0.0 or ws > saturated_humidity(ts, pressure):
        raise scope_error(
            CALC_ID,
            "no air of this temperature can remove both loads.",
            "Dry the air at a lower temperature and reheat it, see mechanical/N-5004, or take a smaller temperature "
            "difference.",
        )
    out = {
        "supply_flow": flow,
        "supply_volume": 3600.0 * flow * volume(ts, ws, pressure),
        "supply_temperature_result": ts,
        "supply_humidity": ws,
        "supply_relative_humidity": relative_humidity(ts, ws, pressure),
        "supply_enthalpy": enthalpy(ts, ws),
        "room_enthalpy": enthalpy(ti, wi),
        "sensible_factor": sensible / (sensible + latent),
    }
    if latent > 0.0:
        out["heat_moisture_ratio"] = (sensible + latent) * LATENT / latent
    dew = coil_dew_point(ti, wi, ts, ws, pressure)
    if dew is None:
        ctx.warn("reheat_needed", "The process line misses the saturation curve: the air has to be reheated.")
    else:
        out["dew_point_room"] = dew
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Supply air: flow and state for the loads of a room",
        version="1.0.0",
        summary=(
            "Flow of supply air that removes the sensible and latent heat of a room, the humidity it must have, "
            "the ratio of heat to moisture, the sensible heat factor and the apparatus dew point of the room."
        ),
        keywords=(
            "supply air flow",
            "supply air temperature difference",
            "room sensible heat factor",
            "heat moisture ratio",
            "apparatus dew point",
            "air conditioning air quantity",
            "RSHF",
            "送风量",
            "送风状态点",
            "热湿比",
            "送风温差",
            "显热比",
        ),
        inputs=(
            *air_inputs("room_", "air in the room", "_i"),
            Param(
                "sensible_load",
                "Sensible heat that the supply air has to remove from the room.",
                unit="kW",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "latent_load",
                "Latent heat to remove. Give this or the moisture load; without both it is 0.",
                unit="kW",
                symbol="Q_l",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "moisture_load",
                "Water vapour set free in the room.",
                unit="kg/h",
                symbol="m_w",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "supply_temperature",
                "Temperature of the supply air. Give this or the difference.",
                unit="degC",
                symbol="t_sg",
                hard_min=-20.0,
                hard_max=60.0,
                required=False,
            ),
            Param(
                "temperature_difference",
                "Room temperature minus supply temperature.",
                unit="delta_degC",
                symbol="Δt_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("supply_flow", "Mass flow of the supply air (dry air).", "kg/s", "m_s"),
            Output("supply_volume", "Volume flow at the supply state.", "m**3/h", "V_s"),
            Output("supply_temperature_result", "Temperature of the supply air.", "degC", "t_s"),
            Output("supply_humidity", "Water in the supply air, kg per kg of dry air.", "1", "W_s"),
            Output("supply_relative_humidity", "Relative humidity of the supply air.", "1", "φ_s"),
            Output("supply_enthalpy", "Enthalpy of the supply air per kg of dry air.", "kJ/kg", "h_s"),
            Output("room_enthalpy", "Enthalpy of the air in the room per kg of dry air.", "kJ/kg", "h_i"),
            Output("sensible_factor", "Room sensible heat factor.", "1", "RSHF"),
            Output("heat_moisture_ratio", "Total heat over moisture.", "kJ/kg", "ε_h"),
            Output(
                "dew_point_room",
                "Apparatus dew point of the room: end of the process line on the saturation curve.",
                "degC",
                "t_ADP",
            ),
        ),
        formulas=(
            "c_p = 1.006 + 1.86·W_i",
            "m_s = Q_s/[c_p·(t_i − t_s)], t_s = t_i − Δt_s",
            "W_s = W_i − Q_l/(2501·m_s), Q_l = 2501·m_w",
            "h = 1.006·t + W·(2501 + 1.86·t)",
            "RSHF = Q_s/(Q_s + Q_l), ε_h = (Q_s + Q_l)/m_w",
            "V_s = m_s·v_s",
            "W_sat(t_ADP) = W_i − (W_i − W_s)·(t_i − t_ADP)/(t_i − t_s)",
        ),
        assumptions=(
            "The room is well mixed, so the air leaves it at the state of the room.",
            "Heat of the fan and of the ducts is part of the sensible load.",
            "Latent heat is counted with 2501 kJ/kg.",
        ),
        limitations=(
            "The least flow for fresh air, air changes or pressure can be larger.",
            (
                "A larger difference saves air and fan power, but the outlets must mix the cold air well enough: see "
                "mechanical/N-1108."
            ),
            (
                "When the process line misses the saturation curve no coil reaches the state without reheat: see "
                "mechanical/N-5004."
            ),
        ),
        sources=(
            NPTEL_AIR,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-5003",
            "mechanical/N-5004",
            "mechanical/D-1001",
            "mechanical/H-7408",
        ),
        formula=_formula,
    )
)
