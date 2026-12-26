"""mechanical/N-5004 — cooling with return air, fresh air and reheat."""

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
    share,
)

CALC_ID = "mechanical/N-5004"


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
    to, wo = humidity_from(CALC_ID, v, "outdoor_", pressure)
    ts, latent = v["supply_temperature"], _latent(v)
    if ts >= ti:
        raise scope_error(CALC_ID, "the supply air is not colder than the room.", "It could not remove heat.")
    flow = v["sensible_load"] / ((1.006 + 1.86 * wi) * (ti - ts))
    ws = wi - latent / (LATENT * flow)
    if one_of(CALC_ID, v, ("fresh_share", "fresh_flow")) == "fresh_share":
        fresh = v["fresh_share"]
    else:
        fresh = v["fresh_flow"] / flow
        if fresh > 1.0 + 1e-9:
            raise scope_error(
                CALC_ID,
                f"the fresh air is more than the supply air of {flow:.4g} kg/s.",
                "Raise the supply temperature, which raises the flow.",
            )
    tc = ts if v["coil_outlet_temperature"] is None else v["coil_outlet_temperature"]
    if tc > ts:
        raise scope_error(CALC_ID, "the coil outlet is warmer than the supply air.", "Reheat only warms the air.")
    if ws < 0.0 or ws > saturated_humidity(tc, pressure):
        raise scope_error(
            CALC_ID,
            "the air behind the coil would be above saturation or drier than dry.",
            "Set a lower coil outlet temperature with reheat, or a higher supply flow.",
        )
    hi, ho, hs, hc = enthalpy(ti, wi), enthalpy(to, wo), enthalpy(ts, ws), enthalpy(tc, ws)
    hm, wm = fresh * ho + (1.0 - fresh) * hi, fresh * wo + (1.0 - fresh) * wi
    tm = (hm - 2501.0 * wm) / (1.006 + 1.86 * wm)
    load = flow * (hm - hc)
    if load <= 0.0 or tm <= tc:
        raise scope_error(CALC_ID, "the mixture is already cold enough.", "Outdoor air alone cools the room here.")
    coil_latent = LATENT * flow * (wm - ws)
    out = {
        "coil_load": load,
        "coil_sensible": load - coil_latent,
        "coil_latent": coil_latent,
        "room_load": flow * (hi - hs),
        "fresh_load": flow * fresh * (ho - hi),
        "reheat": flow * (hs - hc),
        "supply_flow": flow,
        "fresh_flow_result": flow * fresh,
        "fresh_share_result": fresh,
        "mixed_temperature": tm,
        "mixed_humidity": wm,
        "supply_humidity": ws,
        "coil_outlet_humidity": relative_humidity(tc, ws, pressure),
        "coil_sensible_factor": (load - coil_latent) / load,
    }
    if wm < ws - 1e-12:
        ctx.warn("humidifying", "The mixture is drier than the supply air: a coil cannot add the water.")
        return out
    dew = coil_dew_point(tm, wm, tc, ws, pressure)
    if dew is None:
        ctx.warn("reheat_needed", "No coil gives this state directly: cool the air deeper and reheat it.")
    else:
        out["dew_point_coil"] = dew
        out["bypass_factor"] = (tc - dew) / (tm - dew)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air conditioning with return and fresh air: coil load and reheat",
        version="1.0.0",
        summary=(
            "Summer operation of an all-air system: supply air for the loads of the room, mixture of return and "
            "fresh air, load of the cooling coil split into room, fresh air and reheat, and the sensible heat "
            "factor and dew point of the coil."
        ),
        keywords=(
            "cooling coil load",
            "mixed air system",
            "fresh air load",
            "return air system",
            "reheat coil capacity",
            "grand sensible heat factor",
            "outdoor air cooling load",
            "air handling unit cooling capacity",
            "一次回风系统",
            "新风负荷",
            "再热量",
            "空调箱冷量",
            "露点送风",
        ),
        inputs=(
            *air_inputs("room_", "air in the room", "_i"),
            *air_inputs("outdoor_", "outdoor air", "_o"),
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
                "Temperature of the supply air.",
                unit="degC",
                symbol="t_s",
                hard_min=-20.0,
                hard_max=60.0,
            ),
            share(
                "fresh_share",
                "Fresh air as a share of the supply air (mass). Give this or the flow.",
                "x_g",
                required=False,
            ),
            Param(
                "fresh_flow", "Mass flow of fresh dry air.", unit="kg/s", symbol="m_og", hard_min=0.0, required=False
            ),
            Param(
                "coil_outlet_temperature",
                "Temperature behind the cooling coil if the air is reheated.",
                unit="degC",
                symbol="t_cg",
                hard_min=-20.0,
                hard_max=60.0,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("coil_load", "Heat taken from the air in the cooling coil.", "kW", "Q_c"),
            Output("coil_sensible", "Sensible part of the coil load.", "kW", "Q_cs"),
            Output("coil_latent", "Latent part of the coil load.", "kW", "Q_cl"),
            Output("room_load", "Load of the room.", "kW", "Q_r"),
            Output("fresh_load", "Load by the fresh air.", "kW", "Q_o"),
            Output("reheat", "Heat added by the reheat coil.", "kW", "Q_h"),
            Output("supply_flow", "Mass flow of the supply air (dry air).", "kg/s", "m_s"),
            Output("fresh_flow_result", "Mass flow of fresh dry air.", "kg/s", "m_o"),
            Output("fresh_share_result", "Fresh air as a share of the supply air.", "1", "x_o"),
            Output("mixed_temperature", "Temperature of the mixture before the coil.", "degC", "t_m"),
            Output("mixed_humidity", "Water in the mixture, kg per kg of dry air.", "1", "W_m"),
            Output("supply_humidity", "Water in the supply air, kg per kg of dry air.", "1", "W_s"),
            Output("coil_outlet_humidity", "Relative humidity behind the cooling coil.", "1", "φ_c"),
            Output("coil_sensible_factor", "Coil sensible heat factor.", "1", "CSHF"),
            Output("dew_point_coil", "Apparatus dew point of the coil.", "degC", "t_D"),
            Output("bypass_factor", "Bypass factor that the coil must have.", "1", "X"),
        ),
        formulas=(
            "m_s = Q_s/[(1.006 + 1.86·W_i)·(t_i − t_s)], W_s = W_i − Q_l/(2501·m_s)",
            "m_o = x_o·m_s",
            "h_m = x_o·h_o + (1 − x_o)·h_i, W_m = x_o·W_o + (1 − x_o)·W_i",
            "Q_c = m_s·(h_m − h_c), W_c = W_s",
            "Q_cl = 2501·m_s·(W_m − W_s), Q_cs = Q_c − Q_cl, CSHF = Q_cs/Q_c",
            "Q_r = m_s·(h_i − h_s), Q_o = m_o·(h_o − h_i), Q_h = m_s·(h_s − h_c)",
            "Q_c = Q_r + Q_o + Q_h",
            "W_sat(t_D) = W_m − (W_m − W_s)·(t_m − t_D)/(t_m − t_c), X = (t_c − t_D)/(t_m − t_D)",
        ),
        assumptions=(
            "Exhaust and return air have the state of the room.",
            "Heat of the fans and ducts is part of the sensible load.",
            "The heat in the condensate is left out.",
            "Without a coil outlet temperature there is no reheat: t_c = t_s.",
        ),
        limitations=(
            "Reheat costs energy twice. Use it only when the coil could not dry the air otherwise.",
            "The factor says which coil is needed; the coil itself is not designed here.",
            "Winter operation with heating and humidifying is not covered.",
        ),
        sources=(
            NPTEL_AIR,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-5001",
            "mechanical/N-5003",
            "mechanical/D-1007",
            "mechanical/D-1009",
        ),
        formula=_formula,
    )
)
