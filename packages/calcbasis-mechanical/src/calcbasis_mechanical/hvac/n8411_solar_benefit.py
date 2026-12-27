"""mechanical/N-8411 — what a solar heating system saves."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50495_BENEFIT

CALC_ID = "mechanical/N-8411"


_COAL = 29.308


def _formula(v, ctx):
    saving = v["collector_area"] * v["annual_irradiation"] * (1.0 - v["loss_rate"]) * v["collector_efficiency"]
    rate, rise, years = v["discount_rate"], v["price_rise"], v["years"]
    if abs(rate - rise) < 1e-12:
        factor = years / (1.0 + rate)
    else:
        factor = (1.0 - ((1.0 + rise) / (1.0 + rate)) ** years) / (rate - rise)
    efficiency = v["appliance_efficiency"]
    heat_price = v["fuel_price"] / (v["heating_value"] * efficiency)
    cost = v["extra_cost"]
    annual_money = saving * heat_price
    money = factor * (annual_money - cost * v["maintenance_share"]) - cost
    carbon = saving * years / (_COAL * efficiency) * v["emission_factor"]
    if money < 0.0:
        ctx.warn(
            "does_not_pay_back",
            "Over the years that were counted the system does not save back what the solar part cost.",
        )
    if rise > rate:
        ctx.warn(
            "price_rises_faster",
            "The price of the fuel rises faster than money is discounted, so the discount factor grows with "
            "every year that is counted.",
        )
    return {
        "annual_saving": saving,
        "lifetime_money": money,
        "discount_factor": factor,
        "heat_price": heat_price,
        "cost_benefit": cost / (saving * years / 3.6),
        "cost_benefit_mj": cost / (saving * years),
        "carbon_saving": carbon,
        "annual_saving_kwh": saving / 3.6,
        "payback": cost / annual_money if annual_money > 0.0 else None,
        "annual_money": annual_money,
    }


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Energy, money and carbon dioxide a solar heating system saves over its life (GB 50495, superseded edition)"
        ),
        version="1.0.1",
        summary=(
            "What a solar heating system saves after annex F of GB 50495: the energy it saves in a year from the "
            "area of its collectors, the sun that falls on them and its efficiency less the losses; the money "
            "that saves over the life of the system with the discount factor of the market rate and the rise in "
            "the price of fuel; the cost of each unit of energy saved, which is the cost benefit ratio; and the "
            "carbon dioxide that is not given off."
        ),
        keywords=(
            "solar heating benefit",
            "yearly energy saved",
            "cost benefit ratio of a solar system",
            "carbon dioxide saved",
            "discount factor",
            "太阳能供热采暖效益",
            "年节能量",
            "费效比",
            "二氧化碳减排量",
            "折现系数",
        ),
        inputs=(
            Param(
                "collector_area",
                "Area of the collectors of the system.",
                unit="m**2",
                symbol="A_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "annual_irradiation",
                "Solar energy that falls on the plane of the collectors in a year.",
                unit="MJ/m**2",
                symbol="J_T",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20000.0,
            ),
            Param(
                "collector_efficiency",
                "Mean efficiency of the collectors over the year.",
                unit="1",
                symbol="η_cd",
                hard_min=0.05,
                hard_max=0.9,
                default=0.45,
                default_reason="a flat plate collector over a year",
            ),
            Param(
                "loss_rate",
                "Share that the pipes, the pumps, the tank and the seasonal store lose. Work it out with mechanical/N-8410.",
                unit="1",
                symbol="η_c",
                hard_min=0.0,
                hard_max=0.6,
                default=0.15,
                default_reason="the middle of the range of annex D",
            ),
            Param(
                "extra_cost",
                "What the solar part of the system cost over a conventional one.",
                unit="1",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e9,
            ),
            Param(
                "fuel_price",
                "Price of the conventional fuel in the year the system is judged.",
                unit="1/kg",
                symbol="C_c0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e5,
            ),
            Param(
                "heating_value",
                "Heating value of that fuel.",
                unit="MJ/kg",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
                default=29.308,
                default_reason="standard coal",
            ),
            Param(
                "appliance_efficiency",
                "Efficiency of the conventional appliance that would have burnt the fuel.",
                unit="1",
                symbol="Eff",
                hard_min=0.1,
                hard_max=1.1,
                default=0.7,
                default_reason="a coal fired boiler",
            ),
            Param(
                "discount_rate",
                "Market discount rate a year, which may be taken as the rate a bank lends at.",
                unit="1",
                symbol="d",
                hard_min=0.0,
                hard_max=0.3,
                default=0.05,
                default_reason="a usual lending rate",
            ),
            Param(
                "price_rise",
                "How much the price of the fuel rises a year.",
                unit="1",
                symbol="e",
                hard_min=0.0,
                hard_max=0.3,
                default=0.03,
                default_reason="a usual rise",
            ),
            Param(
                "years",
                "Years the saving is counted over, from the day the system starts. The annex takes the life of the collector field, 10 to 15 years.",
                unit="a",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
                default=15.0,
                default_reason="the upper end of the life the annex gives",
            ),
            Param(
                "maintenance_share",
                "What the system costs to keep up each year, as a share of what the solar part cost. The annex takes 1 %.",
                unit="1",
                symbol="DJ",
                hard_min=0.0,
                hard_max=0.2,
                default=0.01,
                default_reason="the 1 % of the annex",
            ),
            Param(
                "emission_factor",
                "Carbon dioxide that comes off for every kg of standard coal. Table F.0.6 gives 2.662 for coal, 1.991 for oil, 1.481 for natural gas and 3.175 for electricity.",
                unit="1",
                symbol="F_co2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
                default=2.662,
                default_reason="coal, from table F.0.6",
            ),
        ),
        outputs=(
            Output("annual_saving", "Energy the system saves in a year.", "MJ", "ΔQ"),
            Output(
                "lifetime_money",
                "Money the system saves over the years that are counted, after what it cost.",
                "1",
                "SAV",
            ),
            Output("discount_factor", "Discount factor of those years.", "1", "PI"),
            Output("heat_price", "Price of the heat the conventional fuel would have given.", "1/MJ", "C_c"),
            Output("cost_benefit", "What each kWh saved costs.", "1/(kW*h)", "B"),
            Output("cost_benefit_mj", "What each MJ saved costs.", "1/MJ", "B_m"),
            Output("carbon_saving", "Carbon dioxide that is not given off over those years.", "kg", "Q_co2"),
            Output("annual_saving_kwh", "Energy the system saves in a year, in kWh.", "kW*h", "ΔQ_k"),
            Output(
                "payback",
                "Years the saving takes to pay back what the solar part cost, without discounting and without the upkeep, which lifetime_money does take off.",
                "a",
                "t_p",
            ),
            Output(
                "annual_money",
                "Money the saved fuel would have cost in the first year, before the upkeep of the system.",
                "1",
                "S_1",
            ),
        ),
        formulas=(
            "ΔQ_save = A_c·J_T·(1 − η_c)·η_cd",
            "PI = [1 − ((1+e)/(1+d))ⁿ]/(d − e), and PI = n/(1+d) where d = e",
            "C_c = C′_c/(q·Eff)",
            "SAV = PI·(ΔQ_save·C_c − A·DJ) − A",
            "B = A/(ΔQ_save·n)",
            "Q_co2 = ΔQ_save·n/(W·Eff)·F_co2 with W = 29.308 MJ/kg",
        ),
        assumptions=(
            "The system saves the same energy every year of its life.",
            "The price of the fuel rises at the same rate every year, and the discount rate stays the same.",
            "What it costs to keep up is the same share of the first cost every year.",
            "The carbon dioxide is worked out from standard coal of 29.308 MJ/kg and the factor of table F.0.6.",
        ),
        limitations=(
            (
                "The cost benefit ratio of clause F.0.5 is printed as the first cost divided by the energy saved over "
                "the years, with the energy in MJ but the ratio named in money for each kWh. Both are reported here; "
                "the one named in the annex is the one per kWh."
            ),
            "The money is in whatever currency the prices were given in. The annex is written for yuan.",
            (
                "The saving is before any subsidy and before the cost of the conventional plant that is still needed "
                "as a back up."
            ),
            (
                "This calculation follows GB 50495-2009. The edition of 2019 replaces it, so the result is for "
                "reference only."
            ),
        ),
        sources=(GB_50495_BENEFIT,),
        related=(
            "mechanical/N-8410",
            "mechanical/N-8405",
            "mechanical/N-8404",
            "mechanical/N-8409",
        ),
        formula=_formula,
    )
)
