"""mechanical/X-2308 — distillation with a carrier gas."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/X-2308"


CARRIER = own(
    "Partial pressures of a vapour in a carrier gas",
    "Law of Dalton in the still and in the condenser.",
)


def _formula(v, ctx):
    part = v["saturation"] * v["vapor_pressure"]
    if part >= v["pressure"]:
        raise scope_error(CALC_ID, "the liquid boils without any gas.", "Check the vapour pressure.")
    ratio = (v["pressure"] - part) / part
    product = v["distillate"] / v["molar_mass"]
    gas = ratio * product
    behind = v["condenser_pressure"] if v["condenser_pressure"] is not None else v["pressure"]
    cold = v["condenser_vapor_pressure"]
    lost = product if cold >= behind else min(gas * cold / (behind - cold), product)
    if lost >= product:
        raise scope_error(CALC_ID, "the condenser is too warm to hold any liquid back.", "Lower its temperature.")
    if lost > 0.05 * product:
        ctx.warn("loss", "More than 5 % of the liquid passes the condenser: cool deeper or return the gas.")
    return {
        "mole_ratio": ratio,
        "gas_flow": gas * v["gas_molar_mass"],
        "gas_volume": 22.414 * gas,
        "gas_per_product": gas * v["gas_molar_mass"] / v["distillate"],
        "loss": lost * v["molar_mass"],
        "recovery": 1.0 - lost / product,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Distillation with an inert carrier gas: gas demand and loss",
        version="1.0.0",
        summary=(
            "Nitrogen or another gas needed to carry a high boiling liquid over below its boiling point, and the "
            "part that the gas takes past the condenser."
        ),
        keywords=(
            "inert gas distillation",
            "carrier gas distillation",
            "nitrogen stripping high boiler",
            "entrainer gas still",
            "惰性气体蒸馏",
            "载气蒸馏",
            "氮气 携带 高沸点",
            "惰性气 用量",
        ),
        inputs=(
            positive("distillate", "Liquid to be carried over.", "kg/h", "m_A"),
            positive("molar_mass", "Molar mass of the liquid.", "g/mol", "M"),
            positive("vapor_pressure", "Vapour pressure of the liquid in the still.", "kPa", "p_1"),
            positive(
                "pressure",
                "Absolute pressure in the still.",
                "kPa",
                "P_1",
                default=101.325,
                default_reason="one atmosphere",
            ),
            Param(
                "saturation",
                "Partial pressure that the gas reaches over the vapour pressure.",
                symbol="E",
                default=0.7,
                default_reason="a value to start with; measure it",
                hard_min=0.01,
                hard_max=1.0,
            ),
            positive(
                "gas_molar_mass", "Molar mass of the gas.", "g/mol", "M_G", default=28.013, default_reason="nitrogen"
            ),
            Param(
                "condenser_vapor_pressure",
                "Vapour pressure of the liquid at the outlet of the condenser.",
                unit="kPa",
                symbol="p_2",
                default=0.0,
                default_reason="nothing is lost",
                hard_min=0.0,
            ),
            positive(
                "condenser_pressure",
                "Absolute pressure in the condenser; without it that of the still.",
                "kPa",
                "P_2",
                required=False,
            ),
        ),
        outputs=(
            Output("mole_ratio", "Gas over vapour, in moles.", "1", "r_G"),
            Output("gas_flow", "Gas.", "kg/h", "m_G"),
            Output("gas_volume", "Gas at 0 °C and 101.325 kPa.", "m**3/h", "Q_N"),
            Output("gas_per_product", "Gas over liquid carried over, by mass.", "1", "g_A"),
            Output("loss", "Liquid that passes the condenser as vapour.", "kg/h", "m_L"),
            Output("recovery", "Part of the liquid that is condensed.", "1", "φ"),
        ),
        formulas=(
            "r_G = (P_1 − E·p_1)/(E·p_1)",
            "n_G = r_G·m_A/M, m_G = n_G·M_G, Q_N = 22.414·n_G",
            "g_A = m_G/m_A",
            "m_L = n_G·M·p_2/(P_2 − p_2), at most m_A",
            "φ = 1 − m_L/m_A",
        ),
        assumptions=(
            "The gas does not dissolve and the vapour is an ideal gas.",
            "The liquid is one substance or a mixture with a constant vapour pressure.",
        ),
        limitations=(
            "The gas also blankets the condenser: its heat transfer is far lower than for pure vapour.",
            "Mist can carry over more than the vapour pressure says.",
            "With steam in place of the gas use mechanical/X-2307.",
        ),
        sources=(CARRIER,),
        related=(
            "mechanical/X-2307",
            "mechanical/X-2309",
            "mechanical/X-7003",
        ),
        formula=_formula,
    )
)
