"""mechanical/X-6104 — power of a wet flue gas scrubber (EPA)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive

CALC_ID = "mechanical/X-6104"


EPA = Source(
    title="EPA Air Pollution Control Cost Manual, section 5, chapter 1: Wet and Dry Scrubbers for Acid Gas Control",
    publisher="U.S. Environmental Protection Agency (EPA)",
    year=2021,
    license_status="method_cited",
    url="https://www.epa.gov/sites/default/files/2021-05/documents/wet_and_dry_scrubbers_section_5_chapter_1_control_cost_manual_7th_edition.pdf",
    note="Equations 1.6, 1.12 and 1.25, with the worked example in section 1.2.4.6.",
)
BTU = 1055.05585262  # J
SULFUR = 453.59237 / (BTU / 1000.0)  # lb/MMBtu in g/GJ
FACTORS = {"bituminous": 1.0, "subbituminous": 1.05, "lignite": 1.07}


def _formula(v, ctx):
    load = v["sulfur_dioxide"] / SULFUR
    share = 0.0112 * math.exp(0.155 * load) * FACTORS[v["coal"]] * v["heat_rate"] / (10.0 * BTU)
    power = 1000.0 * share * v["gross_power"]
    out = {
        "power": power,
        "share": 100.0 * share,
        "energy_per_sulfur": 1e6 * share / (v["heat_rate"] * v["sulfur_dioxide"]) * 1000.0,
    }
    if v["hours"] is not None:
        out["energy"] = power * v["hours"] / 1000.0
        if v["power_price"] is not None:
            out["annual_cost"] = 1000.0 * out["energy"] * v["power_price"]
    if load > 8.0:
        ctx.warn("much_sulfur", "Such sulfur contents are rare; the exponential of the estimate climbs fast there.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Power demand of a wet flue gas desulfurization plant (EPA cost manual)",
        version="1.0.0",
        summary=(
            "Electric power that a wet limestone scrubber behind a coal-fired boiler takes, fan included, from "
            "the size of the unit, its heat rate and the sulfur dioxide in the flue gas, with energy and cost for "
            "a year."
        ),
        keywords=(
            "FGD auxiliary power",
            "wet scrubber power consumption",
            "desulfurization electricity",
            "parasitic load scrubber",
            "EPA control cost manual scrubber",
            "脱硫 电耗",
            "湿法脱硫 厂用电率",
            "脱硫系统 耗电量",
            "石灰石石膏法 电耗",
            "烟气脱硫 用电",
        ),
        inputs=(
            positive("gross_power", "Gross electric power of the unit.", "MW", "P_g", hard_max=5000.0),
            Param(
                "heat_rate",
                "Heat of the fuel for each kilowatt-hour of gross power.",
                unit="kJ/(kW*h)",
                symbol="q_h",
                hard_min=3600.0,
                hard_max=40000.0,
            ),
            positive(
                "sulfur_dioxide",
                "Sulfur dioxide ahead of the scrubber for each unit of heat in the fuel.",
                "g/GJ",
                "e_S",
                hard_max=10000.0,
            ),
            Param(
                "coal",
                "Coal: bituminous, subbituminous (Powder River Basin) or lignite.",
                kind="choice",
                choices=("bituminous", "subbituminous", "lignite"),
                default="bituminous",
                default_reason="coal of the worked example",
            ),
            positive("hours", "Hours at full load in a year.", "h", "t_a", required=False, hard_max=8784.0),
            positive("power_price", "Price of a kilowatt-hour, in your currency.", "1", "c_e", required=False),
        ),
        outputs=(
            Output("power", "Electric power of the scrubber plant.", "kW", "P_s"),
            Output("share", "The same over the gross power of the unit.", "%", "s_P"),
            Output("energy", "Electric energy in a year.", "MW*h", "W_a"),
            Output("annual_cost", "Cost of the electricity in a year, in your currency.", "1", "C_a"),
            Output(
                "energy_per_sulfur",
                "Electric energy for each kilogram of sulfur dioxide ahead of the scrubber.",
                "kW*h/kg",
                "w_S",
            ),
        ),
        formulas=(
            "S = e_S/429.92, in lb/MMBtu",
            "f_H = q_h/10550.56",
            "P_s = 1000·0.0112·exp(0.155·S)·f_C·f_H·P_g",
            "f_C = 1 (bituminous), 1.05 (subbituminous), 1.07 (lignite)",
            "s_P = P_s/(10·P_g), W_a = P_s·t_a/1000, C_a = 1000·W_a·c_e",
            "w_S = P_s/(P_g·q_h·e_S/10⁶)",
        ),
        assumptions=(
            (
                "Limestone scrubber with forced oxidation behind a coal-fired boiler; the additional power of the fan "
                "is included."
            ),
        ),
        limitations=(
            (
                "A statistical estimate for budgets, made for units in the United States; fans and pumps of a real "
                "plant follow from their pressure and flow."
            ),
            "Made for boilers of power plants; small boilers and other fuels lie outside.",
        ),
        sources=(EPA,),
        related=(
            "mechanical/X-6103",
            "mechanical/X-6106",
            "mechanical/X-6108",
            "mechanical/Q-1101",
        ),
        formula=_formula,
    )
)
