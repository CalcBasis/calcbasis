"""mechanical/N-8201 — heat balance of a single-effect absorption cycle."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-8201"


def _formula(v, ctx):
    dilute, strong = v["dilute_concentration"], v["strong_concentration"]
    if strong <= dilute:
        raise scope_error(
            CALC_ID,
            "the generator does not concentrate the solution.",
            "strong_concentration must be above dilute_concentration.",
        )
    lift = v["evaporator_vapour"] - v["condensate"]
    if lift <= 0.0:
        raise scope_error(CALC_ID, "the evaporator takes up no heat.", "evaporator_vapour must be above condensate.")
    refrigerant = v["cooling_load"] / lift
    ratio = strong / (strong - dilute)
    weak_flow = ratio * refrigerant
    strong_flow = weak_flow - refrigerant
    duty = v["exchanger_duty"]
    into_generator = v["dilute_enthalpy"] + duty / weak_flow
    into_absorber = v["strong_enthalpy"] - duty / strong_flow
    generator = refrigerant * v["generator_vapour"] + strong_flow * v["strong_enthalpy"] - weak_flow * into_generator
    absorber = refrigerant * v["evaporator_vapour"] + strong_flow * into_absorber - weak_flow * v["dilute_enthalpy"]
    condenser = refrigerant * (v["generator_vapour"] - v["condensate"])
    if generator <= 0.0:
        raise scope_error(CALC_ID, "the generator needs no heat.", "Check the enthalpies of the solution.")
    if absorber <= 0.0:
        ctx.warn("absorber_negative", "The absorber takes up heat instead of giving it off. Check the enthalpies.")
    return {
        "refrigerant_flow": refrigerant,
        "dilute_flow": weak_flow,
        "strong_flow": strong_flow,
        "circulation_ratio": ratio,
        "degassing_range": strong - dilute,
        "generator_heat": generator,
        "absorber_heat": absorber,
        "condenser_heat": condenser,
        "cop": v["cooling_load"] / generator,
        "rejected_heat": absorber + condenser,
        "balance_error": (generator + v["cooling_load"] + v["pump_power"] - absorber - condenser) / generator,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Single-effect absorption chiller: solution flows, generator, absorber and condenser heat",
        version="1.0.0",
        summary=(
            "Refrigerant and solution flows of a single-effect absorption chiller from the two concentrations, "
            "and the heat of generator, absorber and condenser with the coefficient of performance, from the "
            "balance of mass, of solute and of energy."
        ),
        keywords=(
            "absorption chiller",
            "lithium bromide cycle",
            "single effect absorption",
            "circulation ratio",
            "generator heat",
            "absorber heat",
            "degassing range",
            "吸收式制冷",
            "溴化锂机组",
            "单效吸收",
            "溶液循环倍率",
            "发生器热量",
            "放气范围",
        ),
        inputs=(
            Param(
                "cooling_load",
                "Capacity of the evaporator.",
                unit="kW",
                symbol="Q_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dilute_concentration",
                "Mass share of the salt in the dilute solution that leaves the absorber.",
                symbol="x_w",
                hard_min=0.2,
                hard_max=0.75,
            ),
            Param(
                "strong_concentration",
                "Mass share of the salt in the strong solution that leaves the generator.",
                symbol="x_s",
                hard_min=0.2,
                hard_max=0.75,
            ),
            Param(
                "evaporator_vapour", "Enthalpy of the vapour that leaves the evaporator.", unit="kJ/kg", symbol="h_10"
            ),
            Param("condensate", "Enthalpy of the condensate that leaves the condenser.", unit="kJ/kg", symbol="h_8"),
            Param("generator_vapour", "Enthalpy of the vapour that leaves the generator.", unit="kJ/kg", symbol="h_7"),
            Param(
                "dilute_enthalpy",
                "Enthalpy of the dilute solution that leaves the absorber.",
                unit="kJ/kg",
                symbol="h_1",
            ),
            Param(
                "strong_enthalpy",
                "Enthalpy of the strong solution that leaves the generator.",
                unit="kJ/kg",
                symbol="h_3",
            ),
            Param(
                "exchanger_duty",
                "Heat that the solution heat exchanger moves from the strong to the dilute solution.",
                unit="kW",
                symbol="Q_x",
                hard_min=0.0,
                default=0.0,
                default_reason="no solution heat exchanger",
            ),
            Param(
                "pump_power",
                "Power of the solution pump, if it is to be counted.",
                unit="kW",
                symbol="W_p",
                hard_min=0.0,
                default=0.0,
                default_reason="the pump is left out",
            ),
        ),
        outputs=(
            Output("refrigerant_flow", "Refrigerant through condenser and evaporator.", "kg/s", "m_r"),
            Output("dilute_flow", "Dilute solution that the pump carries.", "kg/s", "m_d"),
            Output("strong_flow", "Strong solution that returns to the absorber.", "kg/s", "m_c"),
            Output("circulation_ratio", "Dilute solution per kg of refrigerant.", "1", "f"),
            Output("degassing_range", "Difference of the two concentrations.", "1", "Δx"),
            Output("generator_heat", "Heat that the generator needs.", "kW", "Q_g"),
            Output("absorber_heat", "Heat that the absorber gives off.", "kW", "Q_a"),
            Output("condenser_heat", "Heat that the condenser gives off.", "kW", "Q_c"),
            Output("cop", "Coefficient of performance on the heat of the generator.", "1", "COP"),
            Output("rejected_heat", "Heat that absorber and condenser give off together.", "kW", "Q_rej"),
            Output("balance_error", "Share by which the energy balance does not close.", "1", "e_b"),
        ),
        formulas=(
            "m_r = Q_e/(h_10 − h_8)",
            "m_d·x_w = m_c·x_s and m_d = m_c + m_r, so f = m_d/m_r = x_s/(x_s − x_w)",
            "m_d = f·m_r, m_c = m_d − m_r",
            "h_2 = h_1 + Q_x/m_d, h_4 = h_3 − Q_x/m_c",
            "Q_g = m_r·h_7 + m_c·h_3 − m_d·h_2",
            "Q_a = m_r·h_10 + m_c·h_4 − m_d·h_1",
            "Q_c = m_r·(h_7 − h_8)",
            "COP = Q_e/Q_g",
            "e_b = (Q_g + Q_e + W_p − Q_a − Q_c)/Q_g",
        ),
        assumptions=(
            "Steady flow. The vessels give off no heat to the room.",
            "The expansion valves of the refrigerant and of the solution keep the enthalpy.",
            "Only the refrigerant leaves the generator as vapour, so the solute stays in the solution.",
        ),
        limitations=(
            (
                "The enthalpies of the solution must come from a chart or program for the pair of substances, with "
                "the same zero point throughout. Water and lithium bromide charts differ from one another."
            ),
            (
                "A small degassing range makes the circulation ratio and with it the pump and the heat exchanger "
                "large. Below about 0.03 the machine crystallizes easily."
            ),
            (
                "Crystallization is not checked here. Compare the strong solution with the crystallization line of "
                "the chart."
            ),
            (
                "The balance error shows whether the enthalpies fit together. More than a few percent means a wrong "
                "state."
            ),
            "Double-effect and absorption heat pumps need their own balance; this is the single-effect cycle.",
        ),
        sources=(
            own(
                "Balance of mass, of solute and of energy over absorber, generator, condenser and evaporator",
                "m_d·x_w = m_c·x_s with m_d = m_c + m_r gives the circulation ratio; each vessel is then closed by its energy balance.",
            ),
        ),
        related=(
            "mechanical/N-8202",
            "mechanical/N-8203",
            "mechanical/N-8001",
        ),
        formula=_formula,
    )
)
