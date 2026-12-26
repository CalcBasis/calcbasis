"""mechanical/N-5202 — heat recovery from exhaust air."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    GB_51350,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    bisect,
    enthalpy,
    humidity_from,
    own,
    relative_humidity,
    saturated_humidity,
    scope_error,
    share,
)

CALC_ID = "mechanical/N-5202"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "outdoor_", pressure)
    t3, w3 = humidity_from(CALC_ID, v, "exhaust_", pressure)
    fresh = v["fresh_flow"]
    ratio = 1.0 if v["exhaust_flow"] is None else fresh / v["exhaust_flow"]
    eta_t, eta_w = v["temperature_efficiency"], v["humidity_efficiency"]
    if max(eta_t, eta_w) * ratio > 1.0 + 1e-9:
        raise scope_error(
            CALC_ID,
            "the exhaust air is too little for this efficiency.",
            "On the fresh air side the efficiency can be at most the exhaust flow over the fresh flow.",
        )
    t2, w2 = t1 - eta_t * (t1 - t3), w1 - eta_w * (w1 - w3)
    if w2 > saturated_humidity(t2, pressure) * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "water of the fresh air would condense.", "The efficiencies do not fit together.")
    h1, h2, h3 = enthalpy(t1, w1), enthalpy(t2, w2), enthalpy(t3, w3)
    h4, w4 = h3 - ratio * (h2 - h1), w3 - ratio * (w2 - w1)
    t4 = (h4 - 2501.0 * w4) / (1.006 + 1.86 * w4)
    if w4 > saturated_humidity(t4, pressure) * (1.0 + 1e-9):
        t4 = bisect(lambda t: _fog_enthalpy(t, w4, pressure) - h4, t4, t3)
        ctx.warn("condensation", "Water condenses in the exhaust air: a drain is needed.")
        if t4 < 0.0:
            ctx.warn("frost", "The exhaust air leaves below 0 °C: the condensate freezes.")
    out = {
        "supply_temperature": t2,
        "supply_humidity": w2,
        "supply_relative_humidity": relative_humidity(t2, w2, pressure),
        "heat_recovered": fresh * (h2 - h1),
        "remaining_load": fresh * (h3 - h2),
        "exhaust_temperature_out": t4,
        "exhaust_humidity_out": w4,
    }
    if abs(h1 - h3) > 1e-6:
        out["enthalpy_efficiency"] = (h1 - h2) / (h1 - h3)
    return out


def _fog_enthalpy(t: float, w: float, pressure: float) -> float:
    """Saturated air with the rest of the water as drops."""
    vapor = min(w, saturated_humidity(t, pressure))
    return enthalpy(t, vapor) + (w - vapor) * 4.186 * t


register(
    Calculation(
        id=CALC_ID,
        name="Heat recovery from exhaust air: heat saved and air states",
        version="1.0.0",
        summary=(
            "Fresh air behind a heat exchanger or energy wheel from its efficiencies, the heat saved, what is "
            "left for the coil, and the state of the exhaust air with a check for condensation and frost."
        ),
        keywords=(
            "exhaust air heat recovery",
            "heat recovery ventilation",
            "energy recovery wheel",
            "ERV HRV calculation",
            "fresh air preheating",
            "frost in heat exchanger",
            "排风热回收",
            "新风热回收量",
            "转轮热回收",
            "全热回收",
        ),
        inputs=(
            *air_inputs("outdoor_", "outdoor air", "_1"),
            *air_inputs("exhaust_", "exhaust air", "_3"),
            Param(
                "fresh_flow",
                "Mass flow of the fresh air (dry air).",
                unit="kg/s",
                symbol="m_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exhaust_flow",
                "Mass flow of the exhaust air (dry air); equal to the fresh air if left out.",
                unit="kg/s",
                symbol="m_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            share("temperature_efficiency", "Exchange efficiency of temperature, on the fresh air side.", "η_t"),
            share(
                "humidity_efficiency",
                "Exchange efficiency of humidity; 0 for plates that pass heat only.",
                "η_w",
                default=0.0,
                default_reason="exchanger for sensible heat",
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("supply_temperature", "Temperature of the fresh air behind the exchanger.", "degC", "t_2"),
            Output("supply_humidity", "Water in the fresh air behind it, kg per kg of dry air.", "1", "W_2"),
            Output("supply_relative_humidity", "Relative humidity of the fresh air behind it.", "1", "φ_2"),
            Output("heat_recovered", "Heat given to the fresh air; negative in summer.", "kW", "Q_f"),
            Output("enthalpy_efficiency", "Exchange efficiency of enthalpy.", "1", "η_h"),
            Output(
                "remaining_load",
                "Heat still needed to bring the fresh air to the state of the exhaust air; negative in summer.",
                "kW",
                "Q_n",
            ),
            Output("exhaust_temperature_out", "Temperature of the exhaust air behind the exchanger.", "degC", "t_4"),
            Output("exhaust_humidity_out", "Water in the exhaust air behind it, kg per kg of dry air.", "1", "W_4"),
        ),
        formulas=(
            "t_2 = t_1 − η_t·(t_1 − t_3)",
            "W_2 = W_1 − η_w·(W_1 − W_3)",
            "Q_f = m_f·(h_2 − h_1)",
            "η_h = (h_1 − h_2)/(h_1 − h_3)",
            "Q_n = m_f·(h_3 − h_2)",
            "h_4 = h_3 − Q_f/m_e, W_4 = W_3 − (m_f/m_e)·(W_2 − W_1)",
            "t_4 = t(h_4, W_4)",
        ),
        assumptions=(
            "All heat and water given by one stream reach the other.",
            "The efficiencies hold for the given flows.",
        ),
        limitations=(
            (
                "When water condenses in the exhaust air the temperature behind the exchanger is the one of saturated "
                "air with fog, and the real efficiency is a little higher; a warning is given."
            ),
            (
                "Below 0 °C the condensate freezes: GB 50189-2015 asks to check for frost in severe cold regions. "
                "Preheat or bypass then."
            ),
            "Power of the fans for the pressure loss of the exchanger has to be set against the heat saved.",
        ),
        sources=(
            GB_51350,
            own("Balance of both streams", "Heat and water given by one stream are taken up by the other."),
            PSYCHROLIB,
        ),
        related=(
            "mechanical/N-5201",
            "mechanical/N-5007",
            "mechanical/N-5004",
        ),
        formula=_formula,
    )
)
