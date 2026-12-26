"""mechanical/X-6003 — heat duty of the reboiler of an amine regenerator."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..unitops._common import latent_heat
from ._common import own, positive, temperature, value_error

CALC_ID = "mechanical/X-6003"


REGENERATOR = own(
    "Heat balance of a regenerator",
    "Derived from the balance of energy over the column with reboiler and condenser; the heat of vaporization of water "
    "is that of mechanical/D-1002.",
)


def _formula(v, ctx):
    warm = v["reboiler_temperature"] - v["feed_temperature"]
    if warm < 0.0:
        raise value_error(CALC_ID, "the reboiler is colder than the feed.", "Check the two temperatures.")
    if v["reflux_temperature"] > v["top_temperature"]:
        raise value_error(CALC_ID, "the reflux is hotter than the top.", "Check the two temperatures.")
    acid = v["acid_gas"]
    reaction = acid * v["heat_of_reaction"] / 3.6
    sensible = v["solution_flow"] * v["solution_heat"] * warm / 3.6
    back = latent_heat(v["top_temperature"]) + 4.19 * (v["top_temperature"] - v["reflux_temperature"])
    water = acid * v["reflux_ratio"] * 18.015 * back / 3600.0
    total = reaction + sensible + water
    out = {
        "reboiler_duty": total,
        "reaction_heat": reaction,
        "sensible_heat": sensible,
        "stripping_heat": water,
        "specific_duty": total * 3.6 / (acid * v["acid_molar_mass"]),
        "condenser_duty": water,
    }
    if v["steam_heat"] is not None:
        out["steam_flow"] = total * 3.6 / v["steam_heat"]
    if v["top_temperature"] > v["reboiler_temperature"]:
        ctx.warn("hot_top", "The top is hotter than the reboiler: check the temperatures.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reboiler duty of an amine regenerator: reaction, sensible heat and stripping steam",
        version="1.0.0",
        summary=(
            "Heat that the regenerator of an amine unit needs, as the sum of the heat that frees the acid gas, "
            "the heat that warms the solution and the steam that leaves with the acid gas at the top, with the "
            "heating steam."
        ),
        keywords=(
            "amine reboiler duty",
            "regenerator heat duty",
            "specific reboiler duty CO2 capture",
            "GJ per tonne CO2",
            "stripping steam reflux ratio",
            "amine regeneration energy",
            "胺液再生热负荷",
            "再沸器热负荷",
            "吨二氧化碳再生能耗",
            "汽提蒸汽",
            "再生塔回流比",
            "解吸塔能耗",
        ),
        inputs=(
            positive("acid_gas", "Acid gas set free.", "kmol/h", "n_A"),
            positive("heat_of_reaction", "Heat needed to free the acid gas from the solution.", "kJ/mol", "h_A"),
            positive("solution_flow", "Mass flow of the lean solution.", "t/h", "m_S"),
            positive("solution_heat", "Specific heat of the solution.", "kJ/(kg*K)", "c_p"),
            temperature("feed_temperature", "Temperature of the rich solution at the inlet of the regenerator.", "t_F"),
            temperature(
                "reboiler_temperature", "Temperature of the lean solution at the outlet of the reboiler.", "t_R"
            ),
            Param(
                "reflux_ratio",
                "Water vapour over acid gas at the top, in moles.",
                symbol="R",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "top_temperature",
                "Temperature at the top of the regenerator.",
                unit="degC",
                symbol="t_T",
                hard_min=0.0,
                hard_max=200.0,
                default=100.0,
                default_reason="near atmospheric pressure",
            ),
            Param(
                "reflux_temperature",
                "Temperature of the water that comes back from the condenser.",
                unit="degC",
                symbol="t_W",
                hard_min=0.0,
                hard_max=200.0,
                default=40.0,
                default_reason="cooled with water",
            ),
            positive(
                "acid_molar_mass",
                "Molar mass of the acid gas.",
                "g/mol",
                "M",
                default=44.01,
                default_reason="carbon dioxide",
            ),
            positive(
                "steam_heat", "Heat that the heating steam gives off by condensing.", "kJ/kg", "h_S", required=False
            ),
        ),
        outputs=(
            Output("reboiler_duty", "Heat duty of the reboiler.", "kW", "Q"),
            Output("reaction_heat", "Heat that frees the acid gas.", "kW", "Q_A"),
            Output("sensible_heat", "Heat that warms the solution.", "kW", "Q_S"),
            Output("stripping_heat", "Heat of the water vapour that leaves at the top.", "kW", "Q_W"),
            Output("specific_duty", "Duty per mass of acid gas.", "GJ/t", "q"),
            Output("condenser_duty", "Heat taken off in the condenser to bring the water back.", "kW", "Q_K"),
            Output("steam_flow", "Heating steam.", "t/h", "m_H"),
        ),
        formulas=(
            "Q = Q_A + Q_S + Q_W",
            "Q_A = n_A·h_A, Q_S = m_S·c_p·(t_R − t_F)",
            "Q_W = n_A·R·18.015 kg/kmol·[h_v(t_T) + 4.19 kJ/(kg·K)·(t_T − t_W)]",
            "Q_K = Q_W",
            "q = Q/(n_A·M), m_H = Q/h_S",
        ),
        assumptions=(
            "Steady state without heat losses; all water vapour of the top is condensed and comes back.",
            "The sensible heat of the acid gas is left out; it is below 1 % of the duty.",
            "h_v is the heat of vaporization of water at the top temperature.",
        ),
        limitations=(
            (
                "The three parts pull against each other: a larger circulation raises the sensible heat, a leaner "
                "solution the stripping steam. Compare several loadings."
            ),
            (
                "The heat of reaction falls with the loading and depends on the amine: take the mean between lean and "
                "rich."
            ),
            "The reflux ratio follows from the equilibrium at the top; it is an input here.",
            "Heat losses come on top.",
        ),
        sources=(REGENERATOR,),
        related=(
            "mechanical/X-6001",
            "mechanical/X-5007",
            "mechanical/X-5203",
            "mechanical/X-7101",
        ),
        formula=_formula,
    )
)
