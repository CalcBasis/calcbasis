"""mechanical/N-5005 — second return air behind the cooling coil."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    NPTEL_AIR,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    bisect,
    enthalpy,
    humidity_from,
    own,
    relative_humidity,
    scope_error,
)

CALC_ID = "mechanical/N-5005"


def _temperature(h: float, w: float) -> float:
    return (h - 2501.0 * w) / (1.006 + 1.86 * w)


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    ti, wi = humidity_from(CALC_ID, v, "room_", pressure)
    to, wo = humidity_from(CALC_ID, v, "outdoor_", pressure)
    ts, wanted = v["supply_temperature"], v["coil_humidity"]
    if ts >= ti:
        raise scope_error(CALC_ID, "the supply air is not colder than the room.", "Lower supply_temperature.")
    supply = v["sensible_load"] / ((1.006 + 1.86 * wi) * (ti - ts))
    ws = wi - v["latent_load"] / 2501.0 / supply
    if ws <= 0.0:
        raise scope_error(CALC_ID, "the supply air cannot take up this moisture.", "Use a higher supply_temperature.")
    hi, hs, ho = enthalpy(ti, wi), enthalpy(ts, ws), enthalpy(to, wo)

    def state(z: float) -> tuple[float, float]:
        w = wi - z * (wi - ws)
        return _temperature(hi - z * (hi - hs), w), w

    def gap(z: float) -> float:
        t, w = state(z)
        return relative_humidity(t, w, pressure) - wanted

    if gap(1.0) > 1e-9:
        raise scope_error(CALC_ID, "the supply air is more humid than coil air.", "Raise supply_temperature.")
    last = min((ti + 40.0) / (ti - ts), wi / (wi - ws) if wi > ws else math.inf) * (1.0 - 1e-9)
    steps = [1.0 + (last - 1.0) * k / 400.0 for k in range(401)]
    top = next((z for z in steps if gap(z) >= 0.0), None)
    if top is None:
        raise scope_error(
            CALC_ID,
            "a coil cannot reach a state on this line.",
            "The moist load is too large: use reheat, mechanical/N-5004.",
        )
    z = 1.0 if top == 1.0 else bisect(gap, top - (last - 1.0) / 400.0, top)
    tc, wc = state(z)
    coil, fresh = supply / z, v["fresh_share"] * supply
    if fresh > coil * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, f"the fresh air is more than the coil air, {1.0 / z:.3g} of the supply.", "Use mechanical/N-5004."
        )
    first = max(coil - fresh, 0.0)
    load = fresh * ho + first * hi - coil * enthalpy(tc, wc)
    if load <= 0.0:
        raise scope_error(CALC_ID, "the coil has nothing to cool.", "The outdoor air is cool: use it without the coil.")
    if tc < 5.0:
        ctx.warn("very_cold_coil", "The air behind the coil is below 5 °C. Usual chilled water cannot do that.")
    dew = bisect(lambda t: wanted - relative_humidity(t, ws, pressure), tc - 60.0, ts)
    reheat = max(supply * (hs - enthalpy(dew, ws)), 0.0)
    return {
        "coil_load": load,
        "supply_flow": supply,
        "coil_flow": coil,
        "second_return": supply - coil,
        "first_return": first,
        "fresh_flow": fresh,
        "coil_outlet_temperature": tc,
        "coil_outlet_humidity": wc,
        "supply_humidity": ws,
        "reheat_saved": reheat,
        "saving": reheat / (load + reheat),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Air conditioning with second return air: coil load without reheat",
        version="1.0.0",
        summary=(
            "Summer operation of an air system that mixes part of the return air in behind the cooling coil: the "
            "state the coil must reach, the three air flows, the coil load, and the reheat and cooling saved "
            "against a system that reheats."
        ),
        keywords=(
            "second return air",
            "secondary return air",
            "face and bypass",
            "coil bypass return",
            "reheat avoidance",
            "return air bypass around coil",
            "二次回风",
            "二次回风系统",
            "机器露点",
            "一次回风再热",
            "回风旁通",
            "再热量节省",
        ),
        inputs=(
            *air_inputs("room_", "air in the room", "_i"),
            *air_inputs("outdoor_", "outdoor air", "_o"),
            Param(
                "sensible_load",
                "Sensible heat of the room.",
                unit="kW",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("latent_load", "Latent heat of the room.", unit="kW", symbol="Q_l", hard_min=0.0),
            Param(
                "supply_temperature",
                "Temperature of the supply air.",
                unit="degC",
                symbol="t_s",
                hard_min=-10.0,
                hard_max=40.0,
            ),
            Param("fresh_share", "Share of the fresh air in the supply air.", symbol="x_o", hard_min=0.0, hard_max=1.0),
            Param(
                "coil_humidity",
                "Relative humidity of the air behind the coil.",
                symbol="φ_c",
                hard_min=0.7,
                hard_max=1.0,
                default=0.95,
                default_reason="usual for coils of four and more rows",
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("coil_load", "Load of the cooling coil.", "kW", "Q_c"),
            Output("supply_flow", "Supply air (dry air).", "kg/s", "m_s"),
            Output("coil_flow", "Air through the coil.", "kg/s", "m_c"),
            Output("second_return", "Return air mixed in behind the coil.", "kg/s", "m_2"),
            Output("first_return", "Return air mixed in before the coil.", "kg/s", "m_1"),
            Output("fresh_flow", "Fresh air.", "kg/s", "m_o"),
            Output("coil_outlet_temperature", "Temperature behind the coil.", "degC", "t_c"),
            Output("coil_outlet_humidity", "Water in the air behind the coil.", "1", "W_c"),
            Output("supply_humidity", "Water in the supply air.", "1", "W_s"),
            Output("reheat_saved", "Reheat that a system without second return air needs.", "kW", "Q_h"),
            Output("saving", "Share of the coil load that is saved against it.", "1", "s_c"),
        ),
        formulas=(
            "m_s = Q_s/[(1.006 + 1.86·W_i)·(t_i − t_s)], W_s = W_i − Q_l/(2501·m_s)",
            "h_c = h_i − z·(h_i − h_s), W_c = W_i − z·(W_i − W_s), z ≥ 1 with φ(t_c, W_c) = φ_c",
            "m_c = m_s/z, m_2 = m_s − m_c",
            "m_o = x_o·m_s, m_1 = m_c − m_o",
            "Q_c = m_c·[(m_o·h_o + m_1·h_i)/m_c − h_c]",
            "Q_h = m_s·(h_s − h_d), φ(t_d, W_s) = φ_c",
            "s_c = Q_h/(Q_c + Q_h)",
        ),
        assumptions=(
            "The room is well mixed. Fan and duct gains are left out; add them to the sensible load.",
            "The air behind the coil lies on the line from the room through the supply state, extended to φ_c.",
        ),
        limitations=(
            "The coil must be colder than for a system with reheat. Check that the chilled water can do it.",
            (
                "When the load falls, the coil state or the split between the return flows has to change. This is one "
                "point of operation."
            ),
            "All the fresh air must pass the coil, so its share cannot exceed that of the coil.",
        ),
        sources=(
            NPTEL_AIR,
            PSYCHROLIB,
            own(
                "Mixing line",
                "Return air and coil air mix on a straight line in enthalpy and humidity, so the coil state lies on the extension of the line from room to supply air.",
            ),
        ),
        related=(
            "mechanical/N-5004",
            "mechanical/N-5003",
            "mechanical/N-5001",
        ),
        formula=_formula,
    )
)
