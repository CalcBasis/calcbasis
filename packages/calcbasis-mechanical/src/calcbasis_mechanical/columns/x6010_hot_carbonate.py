"""mechanical/X-6010 — hot potassium carbonate circulation."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import fraction, inner_fraction, own, positive, value_error

CALC_ID = "mechanical/X-6010"


BALANCE = own(
    "Balance of a carbonate unit",
    "One mole of carbon dioxide turns one mole of carbonate into two of bicarbonate; molar masses of the elements.",
)
CO2, WATER, CARBONATE, BICARBONATE = 44.010, 18.015, 138.205, 100.115


def _formula(v, ctx):
    y1, y2 = v["inlet_fraction"], v["outlet_fraction"]
    lean, rich = v["lean_conversion"], v["rich_conversion"]
    if y2 >= y1:
        raise value_error(CALC_ID, "the cleaned gas must hold less carbon dioxide than the feed.", "Check y_1 and y_2.")
    if rich <= lean:
        raise value_error(
            CALC_ID, "the rich solution must be converted further than the lean one.", "Check X_1 and X_2."
        )
    removed = v["gas_flow"] * (y1 - y2) / (1.0 - y2)
    mass = CARBONATE * removed / (v["carbonate_share"] * (rich - lean))
    volume = mass / v["density"]
    turned = v["carbonate_share"] * rich / CARBONATE  # kmol of carbonate turned per kg of solution
    out = {
        "co2_removed": removed,
        "removal": 100.0 * removed / (v["gas_flow"] * y1),
        "circulation": volume,
        "solution_mass": mass,
        "loading": 22.414 * removed / volume,
        "water_bound": WATER * removed,
        "bicarbonate_share": 2.0 * BICARBONATE * turned / (1.0 + CO2 * turned),
    }
    if v["specific_heat_duty"] is not None:
        out["reboiler_duty"] = v["specific_heat_duty"] * CO2 * removed / 3.6
    if v["carbonate_share"] > 0.4:
        ctx.warn("strong_solution", "Above 40 % carbonate the bicarbonate can crystallise even in a hot solution.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Circulation of a hot potassium carbonate solution for carbon dioxide removal",
        version="1.0.0",
        summary=(
            "Solution flow of a hot carbonate unit from the carbon dioxide to remove and the conversion of the "
            "carbonate before and after the absorber, with the loading, the water it binds and the heat for the "
            "stripper."
        ),
        keywords=(
            "hot potassium carbonate",
            "Benfield process",
            "carbonate conversion",
            "CO2 removal carbonate circulation",
            "potash solution",
            "热碳酸钾",
            "热钾碱法",
            "脱碳 循环量",
            "本菲尔 脱碳",
            "碳酸氢钾 转化率",
        ),
        inputs=(
            positive("gas_flow", "Gas to the absorber.", "kmol/h", "G"),
            inner_fraction("inlet_fraction", "Mole fraction of carbon dioxide in this gas.", "y_1"),
            fraction("outlet_fraction", "Mole fraction of carbon dioxide in the cleaned gas.", "y_2"),
            inner_fraction(
                "carbonate_share",
                "Mass fraction of potassium carbonate in the solution, counted without conversion.",
                "w",
            ),
            positive("density", "Density of the solution, counted for the same state.", "kg/m**3", "ρ_l"),
            fraction("lean_conversion", "Share of the carbonate turned into bicarbonate in the lean solution.", "X_1"),
            fraction("rich_conversion", "Share of the carbonate turned into bicarbonate in the rich solution.", "X_2"),
            positive(
                "specific_heat_duty",
                "Heat of the stripper for each kilogram of carbon dioxide.",
                "MJ/kg",
                "q_R",
                required=False,
            ),
        ),
        outputs=(
            Output("co2_removed", "Carbon dioxide removed.", "kmol/h", "n_C"),
            Output("removal", "Share of the carbon dioxide removed.", "%", "η_C"),
            Output("circulation", "Flow of the solution.", "m**3/h", "Q_l"),
            Output("solution_mass", "Mass flow of the solution.", "kg/h", "m_l"),
            Output(
                "loading",
                "Carbon dioxide taken up as gas at 0 °C and 101.325 kPa for each volume of solution.",
                "m**3/m**3",
                "V_C",
            ),
            Output("water_bound", "Water bound by the reaction.", "kg/h", "m_w"),
            Output("bicarbonate_share", "Mass fraction of potassium bicarbonate in the rich solution.", "1", "w_B"),
            Output("reboiler_duty", "Heat for the stripper.", "kW", "Q_R"),
        ),
        formulas=(
            "CO2 + K2CO3 + H2O = 2 KHCO3",
            "n_C = G·(y_1 − y_2)/(1 − y_2), η_C = 100·n_C/(G·y_1)",
            "m_l = 138.205·n_C/[w·(X_2 − X_1)], Q_l = m_l/ρ_l",
            "V_C = 22.414·n_C/Q_l, m_w = 18.015·n_C",
            "w_B = 2·100.115·w·X_2/(138.205 + 44.010·w·X_2)",
            "Q_R = q_R·44.010·n_C/3.6",
        ),
        assumptions=(
            "Only carbon dioxide leaves the gas. The other gases do not dissolve.",
            (
                "The solution is counted as if all bicarbonate were still carbonate; the rich solution is heavier by "
                "the carbon dioxide taken up."
            ),
        ),
        limitations=(
            (
                "The conversions must come from the equilibrium and the rate at the pressure of the plant. This "
                "balance does not show if they can be reached."
            ),
            (
                "Too strong a solution lets bicarbonate crystallise when it cools. Check its share against solubility "
                "data."
            ),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/X-6001",
            "mechanical/X-6003",
            "mechanical/X-5203",
        ),
        formula=_formula,
    )
)
