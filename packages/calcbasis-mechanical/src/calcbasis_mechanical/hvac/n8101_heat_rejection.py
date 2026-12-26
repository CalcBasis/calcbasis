"""mechanical/N-8101 — condenser heat and heat rejection ratio."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_CONDENSER, missing, one_of, scope_error

CALC_ID = "mechanical/N-8101"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("cop", "power"))
    load = v["cooling_load"]
    power = v["power"] if given == "power" else load / v["cop"]
    heat = load + (1.0 - v["lost_share"]) * power
    out = {"heat_rejected": heat, "rejection_ratio": heat / load, "compressor_power": power}
    if v["coolant_flow"] is not None and v["coolant_rise"] is not None:
        raise scope_error(CALC_ID, "flow and rise of the coolant fix each other.", "Give one of them.")
    if v["coolant_flow"] is None and v["coolant_rise"] is None:
        if v["conductance"] is not None or v["inlet_temperature"] is not None:
            raise missing(CALC_ID, "the coolant is not fixed.", "Give coolant_flow or coolant_rise.")
        return out
    flow = v["coolant_flow"] or heat / (v["coolant_heat"] * v["coolant_rise"])
    rise = heat / (flow * v["coolant_heat"])
    out["coolant_flow"], out["rise"] = flow, rise
    if v["conductance"] is not None:
        out["mean_difference"] = heat / v["conductance"]
    if v["inlet_temperature"] is not None:
        leaving = v["inlet_temperature"] + rise
        if leaving > 100.0:
            raise scope_error(CALC_ID, f"the coolant would leave at {leaving:.0f} °C.", "Raise its flow.")
        out["outlet_temperature"] = leaving
        if v["conductance"] is not None:
            units = v["conductance"] / (flow * v["coolant_heat"])
            condensing = leaving + rise / math.expm1(min(units, 700.0))
            if condensing > 150.0:
                raise scope_error(
                    CALC_ID, f"the refrigerant would condense at {condensing:.0f} °C.", "The condenser is too small."
                )
            out["condensing_temperature"] = condensing
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Condenser: heat rejection ratio, coolant and condensing temperature",
        version="1.0.0",
        summary=(
            "Heat that the condenser of a refrigeration machine gives off, its ratio to the refrigeration "
            "capacity, the outlet temperature or the flow of the cooling water, and the condensing temperature "
            "from the thermal conductance of the condenser."
        ),
        keywords=(
            "heat rejection ratio",
            "condenser heat load",
            "condensing temperature",
            "cooling water flow of a chiller",
            "condenser UA",
            "logarithmic mean temperature difference",
            "冷凝器散热量",
            "冷凝热",
            "散热比",
            "冷凝温度",
            "冷凝负荷系数",
            "冷却水量",
        ),
        inputs=(
            Param(
                "cooling_load",
                "Refrigeration capacity.",
                unit="kW",
                symbol="Q_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cop",
                "Coefficient of performance for cooling, instead of the power.",
                symbol="COP",
                hard_min=0.1,
                hard_max=30.0,
                required=False,
            ),
            Param(
                "power",
                "Power that goes into the refrigerant, instead of the coefficient of performance.",
                unit="kW",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "lost_share",
                "Share of the power that leaves the compressor by other ways than the condenser, such as oil cooler and casing.",
                symbol="f_l",
                hard_min=0.0,
                hard_max=0.5,
                default=0.0,
                default_reason="all power goes to the condenser",
            ),
            Param(
                "coolant_flow",
                "Flow of the cooling water or air.",
                unit="kg/s",
                symbol="m_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "coolant_rise",
                "Temperature rise of the coolant, instead of its flow.",
                unit="delta_degC",
                symbol="Δt_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "coolant_heat",
                "Specific heat of the coolant.",
                unit="kJ/(kg*K)",
                symbol="c_w",
                hard_min=0.5,
                hard_max=6.0,
                default=4.187,
                default_reason="water",
            ),
            Param(
                "inlet_temperature",
                "Temperature of the coolant at the inlet.",
                unit="degC",
                symbol="t_1",
                hard_min=-40.0,
                hard_max=80.0,
                required=False,
            ),
            Param(
                "conductance",
                "Thermal conductance of the condenser: heat transfer coefficient times area.",
                unit="kW/K",
                symbol="UA",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("heat_rejected", "Heat given off by the condenser.", "kW", "Q_c"),
            Output("rejection_ratio", "Heat rejection ratio.", "1", "HRR"),
            Output("compressor_power", "Power that goes into the refrigerant.", "kW", "W_c"),
            Output("coolant_flow", "Flow of the coolant.", "kg/s", "m_c"),
            Output("rise", "Temperature rise of the coolant.", "delta_degC", "Δt_c"),
            Output("outlet_temperature", "Temperature of the coolant at the outlet.", "degC", "t_2"),
            Output("condensing_temperature", "Condensing temperature.", "degC", "t_c"),
            Output("mean_difference", "Logarithmic mean temperature difference.", "delta_degC", "Δt_m"),
        ),
        formulas=(
            "W_c = W or Q_e/COP",
            "Q_c = Q_e + (1 − f_l)·W_c",
            "HRR = Q_c/Q_e",
            "m_c = m_w or Q_c/(c_w·Δt_w)",
            "Δt_c = Q_c/(m_c·c_w)",
            "t_2 = t_1 + Δt_c",
            "t_c = t_2 + Δt_c/[exp(UA/(m_c·c_w)) − 1]",
            "Δt_m = Q_c/UA",
        ),
        assumptions=(
            (
                "The refrigerant condenses at one temperature along the whole condenser. The superheat of the "
                "discharge gas and the subcooling are counted in the heat, not in the temperatures."
            ),
            "The conductance is constant.",
        ),
        limitations=(
            "The conductance must include fouling.",
            "For the capacity of the cooling tower add the heat of the cooling water pump.",
            (
                "An open compressor gives the loss of its motor to the machine room; a hermetic one gives it to the "
                "refrigerant, so take its electric power."
            ),
        ),
        sources=(NPTEL_CONDENSER,),
        related=(
            "mechanical/N-8001",
            "mechanical/N-9001",
            "mechanical/N-7101",
        ),
        formula=_formula,
    )
)
