"""mechanical/N-5201 — measured efficiency of heat recovery."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    GB_51350,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    enthalpy,
    humidity_from,
    scope_error,
)

CALC_ID = "mechanical/N-5201"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "outdoor_", pressure)
    t2, w2 = humidity_from(CALC_ID, v, "supply_", pressure)
    t3, w3 = humidity_from(CALC_ID, v, "exhaust_", pressure)
    h1, h2, h3 = enthalpy(t1, w1), enthalpy(t2, w2), enthalpy(t3, w3)
    out = {"enthalpy_change": h2 - h1}
    for name, a, b, c, least in (
        ("temperature_efficiency", t1, t2, t3, 1e-6),
        ("humidity_efficiency", w1, w2, w3, 1e-9),
        ("enthalpy_efficiency", h1, h2, h3, 1e-6),
    ):
        if abs(a - c) > least:
            out[name] = (a - b) / (a - c)
    if len(out) == 1:
        raise scope_error(CALC_ID, "outdoor and exhaust air are the same.", "There is nothing to recover.")
    if any(not -0.02 <= x <= 1.02 for name, x in out.items() if name.endswith("efficiency")):
        ctx.warn("implausible", "An efficiency lies outside 0 to 1: check the sensors, leakage and fan heat.")
    if v["air_flow"] is not None:
        out["heat_recovered"] = v["air_flow"] * (h2 - h1)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat recovery of ventilation: efficiency from measured air",
        version="1.0.0",
        summary=(
            "Exchange efficiencies of temperature, humidity and enthalpy of a ventilation heat exchanger or "
            "energy wheel from the states of the outdoor air, the supply air behind it and the exhaust air before "
            "it."
        ),
        keywords=(
            "heat recovery efficiency",
            "enthalpy wheel efficiency",
            "sensible effectiveness",
            "total heat exchanger",
            "energy recovery ventilator test",
            "热回收效率",
            "全热交换效率",
            "显热交换效率",
            "湿度交换效率",
            "焓交换效率",
        ),
        inputs=(
            *air_inputs("outdoor_", "outdoor air before the exchanger", "_1"),
            *air_inputs("supply_", "fresh air behind the exchanger", "_2"),
            *air_inputs("exhaust_", "exhaust air before the exchanger", "_3"),
            Param(
                "air_flow",
                "Mass flow of the fresh air (dry air), for the heat recovered.",
                unit="kg/s",
                symbol="m_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("temperature_efficiency", "Exchange efficiency of temperature.", "1", "η_t"),
            Output("humidity_efficiency", "Exchange efficiency of humidity.", "1", "η_w"),
            Output("enthalpy_efficiency", "Exchange efficiency of enthalpy.", "1", "η_h"),
            Output(
                "enthalpy_change",
                "Enthalpy given to the fresh air per kg of dry air; negative in summer.",
                "kJ/kg",
                "Δh",
            ),
            Output("heat_recovered", "Heat given to the fresh air; negative in summer.", "kW", "Q_f"),
        ),
        formulas=(
            "η_t = (t_1 − t_2)/(t_1 − t_3)",
            "η_w = (W_1 − W_2)/(W_1 − W_3)",
            "η_h = (h_1 − h_2)/(h_1 − h_3)",
            "Δh = h_2 − h_1, Q_f = m_f·Δh",
        ),
        assumptions=(
            "Both flows are nearly equal: the standard asks for exhaust of 90 to 100 % of the fresh air.",
            "The states are steady means.",
        ),
        limitations=(
            "Leakage of exhaust air into the fresh air looks like recovery and raises all three values.",
            "Heat of a fan between the sensors counts as recovery too.",
            (
                "A value is left out when both airs are the same in it. Small differences make the efficiencies "
                "uncertain."
            ),
        ),
        sources=(
            GB_51350,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-5202",
            "mechanical/D-1001",
        ),
        formula=_formula,
    )
)
