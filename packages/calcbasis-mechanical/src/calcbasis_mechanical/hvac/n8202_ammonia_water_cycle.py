"""mechanical/N-8202 — ammonia-water absorption cycle with its rectifier."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import NPTEL_AMMONIA

CALC_ID = "mechanical/N-8202"


def _formula(v, ctx):
    strong, weak = v["strong_concentration"], v["weak_concentration"]
    product, vapour = v["product_concentration"], v["vapour_concentration"]
    if strong <= weak:
        raise CalcError(
            "out_of_scope",
            "The strong solution does not hold more ammonia than the weak one.",
            hint="The solution that leaves the absorber has to be richer than the one that goes back from the generator.",
        )
    liquid = v["reflux_concentration"]
    if product < vapour:
        raise CalcError(
            "out_of_scope",
            "The product is poorer than the vapour that leaves the generator, so the dephlegmator would make the vapour worse instead of better.",
            hint="Give a product concentration at or above the vapour of the generator, because rectification enriches the vapour.",
        )
    if liquid >= vapour:
        raise CalcError(
            "out_of_scope",
            "The liquid the dephlegmator sends back is not poorer than the vapour that leaves the generator.",
            hint="The condensate that falls back carries less ammonia than the vapour it came from, so give it a lower concentration.",
        )
    ratio = (product - weak) / (strong - weak)
    refrigerant = v["refrigeration"] / v["evaporator_enthalpy_rise"]
    strong_flow = ratio * refrigerant
    reflux = refrigerant * (product - vapour) / (vapour - liquid)
    if reflux <= 0.0:
        ctx.warn(
            "no_rectification",
            "The vapour of the generator is already as rich as the product, so the dephlegmator sends nothing back.",
        )
    generator_vapour = refrigerant + reflux
    generator = generator_vapour * v["generator_enthalpy"]
    absorber = refrigerant * v["absorber_enthalpy"]
    condenser = refrigerant * v["condenser_enthalpy"]
    rectifier = reflux * v["reflux_enthalpy"]
    pump = strong_flow * v["pump_work"]
    if ratio > 50.0:
        ctx.warn(
            "narrow_range",
            "The two solutions are so close together that more than fifty times the refrigerant has to be pumped round.",
        )
    return {
        "refrigerant_flow": refrigerant,
        "vapour_flow": generator_vapour,
        "reflux_flow": reflux,
        "strong_flow": strong_flow,
        "weak_flow": strong_flow - refrigerant,
        "circulation_ratio": ratio,
        "reflux_ratio": reflux / refrigerant,
        "generator_load": generator,
        "absorber_load": absorber,
        "condenser_load": condenser,
        "rectifier_load": rectifier,
        "pump_power": pump,
        "cop": v["refrigeration"] / (generator + pump),
        "balance": v["refrigeration"] + generator + pump - absorber - condenser - rectifier,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ammonia-water absorption cycle: solution flows, rectification and the loads of every part",
        version="1.0.0",
        summary=(
            "Ammonia-water absorption chiller after the balances of lecture 16: the circulation ratio from the "
            "strong and the weak solution, the vapour that the dephlegmator sends back, the ammonia that reaches "
            "the condenser, and the heat of the generator, the absorber, the condenser, the evaporator and the "
            "dephlegmator, with the coefficient of performance."
        ),
        keywords=(
            "ammonia water absorption",
            "rectification load",
            "dephlegmator",
            "circulation ratio of a solution",
            "absorption chiller balances",
            "氨水吸收式",
            "精馏负荷",
            "分凝器",
            "溶液循环倍率",
            "吸收式制冷平衡",
        ),
        inputs=(
            Param(
                "refrigeration",
                "Cooling the evaporator has to give.",
                unit="kW",
                symbol="Q_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strong_concentration",
                "Ammonia in the strong solution that leaves the absorber, by mass.",
                unit="1",
                symbol="ξ_s",
                hard_min=0.05,
                hard_max=1.0,
                default=0.4,
                default_reason="a usual strong solution",
            ),
            Param(
                "weak_concentration",
                "Ammonia in the weak solution that goes back from the generator, by mass.",
                unit="1",
                symbol="ξ_w",
                hard_min=0.01,
                hard_max=1.0,
                default=0.3,
                default_reason="a usual weak solution",
            ),
            Param(
                "vapour_concentration",
                "Ammonia in the vapour that leaves the generator, before the dephlegmator cleans it.",
                unit="1",
                symbol="ξ_g",
                hard_min=0.5,
                hard_max=1.0,
                default=0.9,
                default_reason="the vapour a generator usually makes",
            ),
            Param(
                "product_concentration",
                "Ammonia in the vapour that leaves the dephlegmator and goes to the condenser. It is richer than the vapour that left the generator, because that is what the rectification does.",
                unit="1",
                symbol="ξ_r",
                hard_min=0.8,
                hard_max=1.0,
                default=0.999,
                default_reason="almost pure ammonia, as a rectifier makes",
            ),
            Param(
                "reflux_concentration",
                "Ammonia in the liquid that the dephlegmator sends back to the generator. It is poorer than the vapour that left the generator.",
                unit="1",
                symbol="ξ_l",
                hard_min=0.05,
                hard_max=1.0,
                default=0.75,
                default_reason="the condensate of a vapour of about nine parts ammonia",
            ),
            Param(
                "evaporator_enthalpy_rise",
                "Enthalpy the refrigerant takes up in the evaporator, from the liquid that leaves the condenser to the vapour that leaves the evaporator.",
                unit="kJ/kg",
                symbol="Δh_e",
                hard_min=1.0,
                hard_max=3000.0,
                default=1100.0,
                default_reason="ammonia between usual temperatures",
            ),
            Param(
                "generator_enthalpy",
                "Heat the generator has to put in for every kg of vapour it makes, taken from the enthalpies of the streams around it.",
                unit="kJ/kg",
                symbol="q_g",
                hard_min=1.0,
                hard_max=5000.0,
                default=1800.0,
                default_reason="a generator of a usual machine",
            ),
            Param(
                "absorber_enthalpy",
                "Heat the absorber has to take out for every kg of vapour it absorbs.",
                unit="kJ/kg",
                symbol="q_a",
                hard_min=1.0,
                hard_max=5000.0,
                default=2000.0,
                default_reason="an absorber of a usual machine",
            ),
            Param(
                "condenser_enthalpy",
                "Heat the condenser takes out for every kg of refrigerant.",
                unit="kJ/kg",
                symbol="q_c",
                hard_min=1.0,
                hard_max=3000.0,
                default=1200.0,
                default_reason="ammonia that condenses at a usual temperature",
            ),
            Param(
                "reflux_enthalpy",
                "Heat the dephlegmator takes out for every kg of liquid it sends back.",
                unit="kJ/kg",
                symbol="q_d",
                hard_min=1.0,
                hard_max=3000.0,
                default=1300.0,
                default_reason="the condensation of the vapour that is sent back",
            ),
            Param(
                "pump_work",
                "Work the solution pump puts in for every kg of strong solution.",
                unit="kJ/kg",
                symbol="w_p",
                hard_min=0.0,
                hard_max=100.0,
                default=0.0,
                default_reason="the pump work is small and is often left out",
            ),
        ),
        outputs=(
            Output(
                "refrigerant_flow",
                "Refrigerant that goes round the condenser, the valve and the evaporator.",
                "kg/s",
                "m_r",
            ),
            Output("vapour_flow", "Vapour the generator makes, before the dephlegmator.", "kg/s", "m_g"),
            Output("reflux_flow", "Liquid the dephlegmator sends back to the generator.", "kg/s", "m_d"),
            Output("strong_flow", "Strong solution the pump carries.", "kg/s", "m_s"),
            Output("weak_flow", "Weak solution that goes back to the absorber.", "kg/s", "m_w"),
            Output("circulation_ratio", "Strong solution over refrigerant.", "1", "f"),
            Output("reflux_ratio", "Liquid sent back over refrigerant.", "1", "R"),
            Output("generator_load", "Heat the generator takes.", "kW", "Q_g"),
            Output("absorber_load", "Heat the absorber gives off.", "kW", "Q_a"),
            Output("condenser_load", "Heat the condenser gives off.", "kW", "Q_c"),
            Output("rectifier_load", "Heat the dephlegmator gives off.", "kW", "Q_d"),
            Output("pump_power", "Power of the solution pump.", "kW", "W_p"),
            Output("cop", "Cooling over the heat of the generator and the work of the pump.", "1", "COP"),
            Output("balance", "Heat in less heat out, which should be near zero.", "kW", "Δ"),
        ),
        formulas=(
            "f = (ξ_r − ξ_w)/(ξ_s − ξ_w)",
            "m_r = Q_e/Δh_e",
            "lever rule of the dephlegmator: m_d/m_r = (ξ_r − ξ_g)/(ξ_g − ξ_l)",
            "m_g = m_r + m_d, m_s = f·m_r, m_w = m_s − m_r",
            "Q_g = m_g·q_g, Q_a = m_r·q_a, Q_c = m_r·q_c, Q_d = m_d·q_d",
            "COP = Q_e/(Q_g + W_p)",
        ),
        assumptions=(
            (
                "The balances are the ones of the lecture: mass, species and energy over the mixing, the heat "
                "exchangers and the separators."
            ),
            (
                "The enthalpies of the streams are given, because they are read from the enthalpy-concentration chart "
                "of ammonia and water, which is not part of this calculation."
            ),
            (
                "The liquid the dephlegmator sends back carries the concentration that is given for it, which on a "
                "real machine is the one of the condensate in equilibrium with the vapour at the top."
            ),
            "Nothing is lost to the room and the valves do not change the enthalpy.",
        ),
        limitations=(
            (
                "The chart of ammonia and water is not built in. Every enthalpy is an input, so the answer is only as "
                "good as the states that are read off the chart."
            ),
            (
                "The rectifying column between the generator and the dephlegmator is not modelled stage by stage. "
                "Only its two ends are in the balances; for the column itself use the distillation calculations of "
                "the X numbers."
            ),
            (
                "A machine with a solution heat exchanger moves heat from the weak to the strong solution; that is "
                "not in these balances, and it lowers the heat of the generator."
            ),
            (
                "The coefficient of performance that comes out is the one of the balances, not of a real machine with "
                "its losses."
            ),
        ),
        sources=(NPTEL_AMMONIA,),
        related=(
            "mechanical/N-8201",
            "mechanical/N-8203",
            "mechanical/X-1001",
            "mechanical/N-8001",
        ),
        formula=_formula,
    )
)
