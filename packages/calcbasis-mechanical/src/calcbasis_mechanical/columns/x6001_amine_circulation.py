"""mechanical/X-6001 — circulation of an amine solution."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, value_error

CALC_ID = "mechanical/X-6001"


LOADING = own(
    "Balance of the acid gas over the absorber",
    "Derived from the balances of moles and heat; loadings, density and heat of absorption belong to the user.",
)


def _formula(v, ctx):
    inlet, outlet, lean, rich = v["acid_inlet"], v["acid_outlet"], v["lean_loading"], v["rich_loading"]
    if outlet >= inlet:
        raise value_error(CALC_ID, "the gas must lose acid gas.", "acid_outlet lies below acid_inlet.")
    if rich <= lean:
        raise value_error(CALC_ID, "the rich loading must be above the lean one.", "Check the loadings.")
    acid = v["gas_flow"] * (inlet - outlet) / (1.0 - outlet)
    amine = acid / (rich - lean)
    mass = amine * v["amine_molar_mass"] / v["amine_mass_fraction"]
    volume = mass / v["solution_density"]
    out = {
        "acid_gas": acid,
        "amine_flow": amine,
        "solution_mass_flow": mass / 1000.0,
        "solution_flow": volume,
        "specific_circulation": volume / acid,
        "removal": acid / (v["gas_flow"] * inlet),
    }
    if v["heat_of_absorption"] is not None:
        if v["solution_heat"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: the temperature rise needs solution_heat.", hint="Give the specific heat."
            )
        out["temperature_rise"] = acid * v["heat_of_absorption"] * 1000.0 / (mass * v["solution_heat"])
        if out["temperature_rise"] > 40.0:
            ctx.warn("hot", "The solution could warm by more than 40 K: check the equilibrium at the hot end.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Circulation of an amine solution from the acid gas load",
        version="1.0.0",
        summary=(
            "Flow of amine solution that removes carbon dioxide and hydrogen sulfide from a gas, from the "
            "difference between rich and lean loading, with the highest temperature rise by the heat of "
            "absorption."
        ),
        keywords=(
            "amine circulation rate",
            "gas sweetening circulation",
            "MEA circulation",
            "MDEA solution flow",
            "acid gas loading",
            "CO2 capture solvent flow",
            "rich lean loading difference",
            "胺液循环量",
            "胺法脱硫",
            "酸气负荷",
            "脱碳溶液循环量",
            "贫液富液负荷",
            "天然气脱硫脱碳",
        ),
        inputs=(
            positive("gas_flow", "Molar flow of the gas at the inlet.", "kmol/h", "G"),
            inner_fraction(
                "acid_inlet",
                "Mole fraction of the acid gases at the inlet, carbon dioxide and hydrogen sulfide together.",
                "y_1",
            ),
            Param(
                "acid_outlet",
                "Mole fraction of the acid gases at the outlet.",
                symbol="y_2",
                hard_min=0.0,
                hard_max=0.999,
                default=0.0,
                default_reason="complete removal",
            ),
            inner_fraction("amine_mass_fraction", "Mass fraction of the amine in the solution.", "w_A"),
            positive(
                "amine_molar_mass",
                "Molar mass of the amine, such as 61.08 for MEA, 105.14 for DEA and 119.16 for MDEA.",
                "g/mol",
                "M_A",
            ),
            Param(
                "lean_loading",
                "Acid gas in the lean solution per mole of amine.",
                symbol="α_L",
                hard_min=0.0,
                hard_max=5.0,
            ),
            positive("rich_loading", "Acid gas in the rich solution per mole of amine.", "1", "α_R", hard_max=5.0),
            positive("solution_density", "Density of the solution.", "kg/m**3", "ρ"),
            positive("heat_of_absorption", "Heat set free per mole of acid gas.", "kJ/mol", "h_A", required=False),
            positive(
                "solution_heat",
                "Specific heat of the solution, needed with heat_of_absorption.",
                "kJ/(kg*K)",
                "c_p",
                required=False,
            ),
        ),
        outputs=(
            Output("acid_gas", "Acid gas removed.", "kmol/h", "n_A"),
            Output("amine_flow", "Amine in circulation.", "kmol/h", "n_S"),
            Output("solution_mass_flow", "Flow of the solution without acid gas.", "t/h", "m_S"),
            Output("solution_flow", "Volume flow of the solution.", "m**3/h", "V_S"),
            Output("specific_circulation", "Solution per kilomole of acid gas removed.", "m**3/kmol", "v_S"),
            Output("removal", "Share of the acid gas that is removed.", "1", "φ"),
            Output("temperature_rise", "Rise of the solution if it takes up all the heat.", "K", "Δt"),
        ),
        formulas=(
            "n_A = G·(y_1 − y_2)/(1 − y_2)",
            "n_S = n_A/(α_R − α_L)",
            "m_S = n_S·M_A/w_A, V_S = m_S/ρ, v_S = V_S/n_A",
            "φ = n_A/(G·y_1)",
            "Δt = n_A·h_A/(m_S·c_p)",
        ),
        assumptions=(
            "Only the acid gases leave the gas; water and hydrocarbons that dissolve are left out.",
            "All heat stays in the solution, which gives the upper limit of its temperature.",
        ),
        limitations=(
            (
                "The rich loading has to stay below equilibrium at the hot bottom of the absorber, so leave a margin, "
                "and below the limit that corrosion allows."
            ),
            (
                "With H₂S and CO₂ together, selective solvents take up only part of the CO₂: enter what is really "
                "removed."
            ),
            "The amine content is that of the solution without acid gas.",
        ),
        sources=(LOADING,),
        related=(
            "mechanical/X-6003",
            "mechanical/X-5007",
            "mechanical/X-5203",
            "mechanical/X-1502",
        ),
        formula=_formula,
    )
)
