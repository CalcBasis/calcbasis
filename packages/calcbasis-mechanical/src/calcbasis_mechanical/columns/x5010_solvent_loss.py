"""mechanical/X-5010 — solvent carried away by a gas."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import R_GAS, ZERO, fraction, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-5010"


SATURATED = own(
    "Balance of a gas that is saturated with vapour",
    "Derived from Dalton's and Raoult's laws and the balance of the solvent over the gas.",
)


def _formula(v, ctx):
    total = v["pressure"]
    if v["temperature"] <= -ZERO:
        raise value_error(CALC_ID, "the temperature is absolute zero.", "Check the temperature.")
    y = v["saturation"] * v["solvent_fraction"] * v["vapor_pressure"] / total
    if y >= 1.0:
        raise scope_error(CALC_ID, "the solvent boils at this pressure.", "Check the vapour pressure and the pressure.")
    if v["inlet_fraction"] >= 1.0:
        raise value_error(CALC_ID, "the gas that enters is pure solvent.", "Check inlet_fraction.")

    def load(y):
        return v["gas_flow"] * v["molar_mass"] * y / (1.0 - y)

    vapor = load(y) - load(v["inlet_fraction"])
    out = {
        "vapor_fraction": y,
        "vapor_loss": vapor,
        "total_loss": vapor + v["droplets"],
        "gas_content": 1000.0 * y * total * v["molar_mass"] / (R_GAS * (v["temperature"] + ZERO)),
    }
    if v["hours"] is not None:
        out["yearly_loss"] = out["total_loss"] * v["hours"] / 1000.0
    if v["cooler_vapor_pressure"] is not None:
        cold = min(y, v["cooler_vapor_pressure"] / total)
        out.update(cooled_fraction=cold, recovered=load(y) - load(cold))
        if cold == y:
            ctx.warn("too_warm", "The cooler is too warm: no solvent condenses.")
    if vapor < 0.0:
        ctx.warn("gain", "The gas brings more solvent than it takes away.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solvent lost with an off-gas by evaporation and as droplets",
        version="1.0.0",
        summary=(
            "Solvent that a gas carries away when it leaves a column or vessel saturated with vapour, with "
            "droplets if they are known, the content of the gas, the loss per year and what a cooler behind it "
            "wins back."
        ),
        keywords=(
            "solvent loss in off-gas",
            "absorbent evaporation loss",
            "solvent vapour in vent gas",
            "entrainment loss of solvent",
            "solvent make-up",
            "amine loss with treated gas",
            "vent condenser recovery",
            "溶剂挥发损失",
            "吸收剂损失",
            "尾气夹带溶剂",
            "溶剂补充量",
            "放空气溶剂含量",
            "尾气冷凝回收溶剂",
        ),
        inputs=(
            positive("gas_flow", "Flow of the gas without the solvent.", "kmol/h", "G"),
            positive("pressure", "Absolute pressure of the gas.", "kPa", "P"),
            temperature("temperature", "Temperature of the gas.", "t"),
            positive("vapor_pressure", "Vapour pressure of the pure solvent at this temperature.", "kPa", "p_s"),
            positive("molar_mass", "Molar mass of the solvent.", "g/mol", "M"),
            Param(
                "solvent_fraction",
                "Mole fraction of the solvent in the liquid, times its activity coefficient if known.",
                symbol="x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=1.0,
                default_reason="pure solvent",
            ),
            Param(
                "saturation",
                "Share of saturation that the gas reaches.",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=1.0,
                default_reason="gas leaves saturated",
            ),
            fraction(
                "inlet_fraction",
                "Mole fraction of the solvent in the gas that enters.",
                "y_0",
                default=0.0,
                default_reason="gas enters without solvent",
            ),
            Param(
                "droplets",
                "Mass of solvent carried as droplets.",
                unit="kg/h",
                symbol="m_e",
                hard_min=0.0,
                default=0.0,
                default_reason="no droplets",
            ),
            positive("hours", "Hours of operation per year.", "h", "τ", required=False),
            positive(
                "cooler_vapor_pressure",
                "Vapour pressure of the pure solvent at the temperature behind a cooler.",
                "kPa",
                "p_c",
                required=False,
            ),
        ),
        outputs=(
            Output("vapor_fraction", "Mole fraction of solvent in the gas that leaves.", "1", "y"),
            Output("vapor_loss", "Solvent lost as vapour, less that which enters.", "kg/h", "m_v"),
            Output("total_loss", "Solvent lost as vapour and as droplets.", "kg/h", "m_L"),
            Output("gas_content", "Mass of solvent vapour per volume of the gas.", "g/m**3", "ρ_v"),
            Output("yearly_loss", "Solvent lost per year.", "t", "m_a"),
            Output("cooled_fraction", "Mole fraction of solvent behind the cooler.", "1", "y_c"),
            Output("recovered", "Solvent vapour that the cooler condenses.", "kg/h", "m_c"),
        ),
        formulas=(
            "y = E·x·p_s/P",
            "m_v = G·M·[y/(1 − y) − y_0/(1 − y_0)]",
            "m_L = m_v + m_e, m_a = m_L·τ/1000",
            "ρ_v = y·P·M/(R·T)",
            "y_c = min(y, p_c/P), m_c = G·M·[y/(1 − y) − y_c/(1 − y_c)]",
        ),
        assumptions=(
            "The vapour is an ideal gas and the pressure stays the same through the cooler.",
            ("The solvent does not react with the gas and is not dissolved in it more than its vapour pressure says."),
            "The liquid that the cooler condenses is pure solvent.",
        ),
        limitations=(
            "At high pressure a gas takes up more solvent than its vapour pressure says.",
            "Losses by breakdown and with the purge come on top.",
            (
                "A salt of the solvent, such as an amine that has bound acid gas, evaporates less: include it in "
                "solvent_fraction."
            ),
        ),
        sources=(SATURATED,),
        related=(
            "mechanical/X-1001",
            "mechanical/X-5007",
            "mechanical/X-7001",
            "mechanical/D-5110",
        ),
        formula=_formula,
    )
)
