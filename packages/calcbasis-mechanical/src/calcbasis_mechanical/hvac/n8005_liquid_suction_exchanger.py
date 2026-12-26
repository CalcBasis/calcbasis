"""mechanical/N-8005 — liquid-suction heat exchanger of a refrigeration cycle."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-8005"


def _formula(v, ctx):
    warm, cold = v["liquid_temperature"], v["vapour_temperature"]
    if warm <= cold:
        raise scope_error(
            CALC_ID, "the liquid is not warmer than the vapour.", "The exchanger would move heat the wrong way."
        )
    mass = v["mass_flow"]
    rate_v, rate_l = mass * v["vapour_capacity"], mass * v["liquid_capacity"]
    most = min(rate_v, rate_l) * (warm - cold)
    heat = v["effectiveness"] * most
    superheat, subcooling = heat / rate_v, heat / rate_l
    out = {
        "heat": heat,
        "specific_heat_moved": heat / mass,
        "vapour_outlet": cold + superheat,
        "liquid_outlet": warm - subcooling,
        "superheat": superheat,
        "subcooling": subcooling,
        "largest_heat": most,
    }
    if v["effect"] is not None:
        out["new_effect"] = v["effect"] + heat / mass
        out["effect_gain"] = heat / mass / v["effect"]
        if v["work"] is not None:
            out["new_cop"] = out["new_effect"] / (v["work"] + heat / mass)
            out["cop_gain"] = out["new_cop"] / (v["effect"] / v["work"]) - 1.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Liquid-suction heat exchanger: heat, superheat, subcooling and the gain in capacity",
        version="1.0.0",
        summary=(
            "Heat that a liquid-suction heat exchanger moves from the liquid to the suction vapour of a "
            "refrigeration cycle, with the superheat and the subcooling it gives, the gain in refrigeration "
            "effect and the temperatures at its outlets."
        ),
        keywords=(
            "liquid suction heat exchanger",
            "internal heat exchanger",
            "suction line heat exchanger",
            "subcooling the liquid",
            "useful superheat",
            "regenerative cycle",
            "回热器",
            "气液热交换器",
            "过冷过热",
            "回热循环",
            "吸气过热",
        ),
        inputs=(
            Param(
                "mass_flow",
                "Refrigerant through the cycle.",
                unit="kg/s",
                symbol="m_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vapour_temperature",
                "Temperature of the vapour that comes from the evaporator.",
                unit="degC",
                symbol="t_1",
                hard_min=-80.0,
                hard_max=40.0,
            ),
            Param(
                "liquid_temperature",
                "Temperature of the liquid that comes from the condenser.",
                unit="degC",
                symbol="t_3",
                hard_min=-40.0,
                hard_max=120.0,
            ),
            Param(
                "effectiveness",
                "Effectiveness: heat moved over the greatest that the temperatures allow.",
                symbol="ε",
                hard_min=0.01,
                hard_max=1.0,
                default=0.6,
                default_reason="usual value of a counterflow suction line exchanger",
            ),
            Param(
                "vapour_capacity",
                "Specific heat of the vapour at constant pressure.",
                unit="kJ/(kg*K)",
                symbol="c_v",
                hard_min=0.3,
                hard_max=3.0,
                default=0.9,
                default_reason="usual value of a halocarbon vapour near 0 °C",
            ),
            Param(
                "liquid_capacity",
                "Specific heat of the liquid.",
                unit="kJ/(kg*K)",
                symbol="c_l",
                hard_min=0.5,
                hard_max=6.0,
                default=1.4,
                default_reason="usual value of a halocarbon liquid near 35 °C",
            ),
            Param(
                "effect",
                "Refrigeration effect of the cycle without the exchanger, to compare.",
                unit="kJ/kg",
                symbol="q_e",
                required=False,
            ),
            Param(
                "work",
                "Work of the compressor per kg without the exchanger, to compare.",
                unit="kJ/kg",
                symbol="w",
                required=False,
            ),
        ),
        outputs=(
            Output("heat", "Heat that the exchanger moves.", "kW", "Q_x"),
            Output("specific_heat_moved", "Heat per kg of refrigerant.", "kJ/kg", "q_x"),
            Output("vapour_outlet", "Temperature of the vapour that leaves to the compressor.", "degC", "t_1x"),
            Output("liquid_outlet", "Temperature of the liquid that leaves to the expansion device.", "degC", "t_3x"),
            Output("superheat", "Superheat that the exchanger adds.", "delta_degC", "Δt_sh"),
            Output("subcooling", "Subcooling that it adds.", "delta_degC", "Δt_sc"),
            Output("largest_heat", "Heat that the temperatures would allow at an effectiveness of 1.", "kW", "Q_max"),
            Output("new_effect", "Refrigeration effect with the exchanger.", "kJ/kg", "q_ex"),
            Output("effect_gain", "Gain in refrigeration effect.", "1", "g_q"),
            Output(
                "new_cop",
                "Coefficient of performance with the exchanger, with the work raised by the same heat.",
                "1",
                "COP_x",
            ),
            Output("cop_gain", "Change of the coefficient of performance.", "1", "g_c"),
        ),
        formulas=(
            "C_v = m_r·c_v, C_l = m_r·c_l, C_min = min(C_v, C_l)",
            "Q_max = C_min·(t_3 − t_1), Q_x = ε·Q_max",
            "q_x = Q_x/m_r",
            "Δt_sh = Q_x/C_v, t_1x = t_1 + Δt_sh",
            "Δt_sc = Q_x/C_l, t_3x = t_3 − Δt_sc",
            "q_ex = q_e + q_x",
            "COP_x = q_ex/(w + q_x), g_q = q_x/q_e, g_c = COP_x/(q_e/w) − 1",
        ),
        assumptions=(
            "Counterflow, no heat to the outside and no pressure loss in the exchanger.",
            "The specific heats stay the same over the temperature range.",
            "The vapour stays vapour and the liquid stays liquid inside the exchanger.",
        ),
        limitations=(
            (
                "The comparison of the coefficient of performance assumes that the compressor takes up the whole heat "
                "of the suction as extra work, which is the unfavourable case. With a real refrigerant the change is "
                "small and can go either way; check it in the property program."
            ),
            "The suction gets warmer, so the discharge gets warmer too. Watch the oil and the motor.",
            (
                "Specific heats of the refrigerant are inputs. Take them at the mean temperature of each side from a "
                "property table."
            ),
            (
                "The exchanger must not be used to cover liquid in the suction. Set the superheat at the evaporator "
                "with mechanical/N-8108."
            ),
        ),
        sources=(
            own(
                "Effectiveness of a counterflow heat exchanger and the energy balance of the cycle",
                "Q = ε·C_min·Δt, and the heat that leaves the liquid raises the refrigeration effect by the same amount.",
            ),
        ),
        related=(
            "mechanical/N-8001",
            "mechanical/N-8003",
            "mechanical/N-8108",
        ),
        formula=_formula,
    )
)
