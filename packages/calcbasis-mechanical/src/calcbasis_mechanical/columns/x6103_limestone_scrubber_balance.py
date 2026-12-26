"""mechanical/X-6103 — limestone, gypsum and water of a wet flue gas desulfurization."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import own, positive

CALC_ID = "mechanical/X-6103"


EPA = Source(
    title="EPA Air Pollution Control Cost Manual, section 5, chapter 1: Wet and Dry Scrubbers for Acid Gas Control",
    publisher="U.S. Environmental Protection Agency (EPA)",
    year=2021,
    license_status="method_cited",
    url="https://www.epa.gov/sites/default/files/2021-05/documents/wet_and_dry_scrubbers_section_5_chapter_1_control_cost_manual_7th_edition.pdf",
    note=("Equations 1.9 and 1.11 for limestone and waste, with calcium ratio 1.03, purity 90 % and moisture 10 %."),
)
BALANCE = own("Mass balance of the reaction to gypsum", "Molar masses from the standard atomic weights.")

SO2, CACO3, GYPSUM, CO2, WATER, OXYGEN = 64.058, 100.086, 172.164, 44.009, 18.015, 31.998


def _formula(v, ctx):
    if (v["chloride"] is None) != (v["chloride_limit"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: a purge needs chloride and chloride_limit.", hint="Give both.")
    removed = v["removal"] * v["sulfur_dioxide"]
    moles = removed / SO2
    stone = v["calcium_ratio"] * moles * CACO3 / v["purity"]
    gypsum = moles * GYPSUM
    rest = stone - moles * CACO3
    moist = (gypsum + rest) / (1.0 - v["moisture"])
    held = v["moisture"] * moist
    out = {
        "removed": removed,
        "limestone": stone,
        "gypsum": gypsum,
        "residue": rest,
        "byproduct": moist,
        "gypsum_purity": gypsum / (gypsum + rest),
        "carbon_dioxide": moles * CO2,
        "oxidation_air": v["excess_air"] * moles * OXYGEN / 2.0 / 0.2314,
    }
    purge = 0.0
    if v["chloride"] is not None:
        purge = max(0.0, v["chloride"] / (v["chloride_limit"] / 1000.0) - held)
        out["purge"] = purge
    out["makeup_water"] = v["evaporation"] + 2.0 * moles * WATER + held + purge
    if v["evaporation"] == 0.0:
        ctx.warn("no_evaporation", "Evaporation usually takes most of the water, and it is not counted here.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Limestone scrubber for flue gas: limestone, gypsum and make-up water",
        version="1.0.0",
        summary=(
            "Limestone that a wet scrubber needs to take sulfur dioxide out of flue gas, the gypsum with its rest "
            "of limestone and inert matter, the carbon dioxide and air of the reaction, and the make-up water "
            "with the purge for chloride."
        ),
        keywords=(
            "limestone consumption FGD",
            "wet flue gas desulfurization gypsum",
            "limestone forced oxidation balance",
            "calcium sulfur ratio",
            "FGD make-up water",
            "chloride purge",
            "石灰石 脱硫 耗量",
            "湿法脱硫 石膏产量",
            "钙硫比",
            "脱硫 补水量",
            "脱硫废水 氯离子",
        ),
        inputs=(
            positive("sulfur_dioxide", "Sulfur dioxide in the flue gas.", "kg/h", "m_1"),
            Param(
                "removal",
                "Share of the sulfur dioxide that is removed.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "calcium_ratio",
                "Calcium fed per sulfur removed, in moles.",
                symbol="r_C",
                default=1.03,
                default_reason="value in the EPA cost manual",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "purity",
                "Mass share of calcium carbonate in the limestone.",
                symbol="w_C",
                default=0.9,
                default_reason="value in the EPA cost manual",
                hard_min=0.3,
                hard_max=1.0,
            ),
            Param(
                "moisture",
                "Mass share of free water in the dewatered gypsum.",
                symbol="w_W",
                default=0.1,
                default_reason="value in the EPA cost manual",
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "evaporation",
                "Water that evaporates into the flue gas.",
                unit="kg/h",
                symbol="m_E",
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "chloride",
                "Chloride that the scrubber catches from coal, limestone and water.",
                unit="kg/h",
                symbol="m_Cl",
                required=False,
                hard_min=0.0,
            ),
            positive(
                "chloride_limit",
                "Highest chloride content of the circulating liquid.",
                "g/kg",
                "w_Cl",
                required=False,
                hard_max=200.0,
            ),
            positive(
                "excess_air",
                "Air blown in over the one the reaction needs.",
                "1",
                "f_L",
                default=1.0,
                default_reason="air of the reaction only",
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("removed", "Sulfur dioxide removed.", "kg/h", "m_2"),
            Output("limestone", "Limestone.", "kg/h", "m_K"),
            Output("gypsum", "Pure gypsum.", "kg/h", "m_G"),
            Output("residue", "Limestone left over and inert matter.", "kg/h", "m_R"),
            Output("byproduct", "Moist gypsum as it leaves the filter.", "kg/h", "m_P"),
            Output("gypsum_purity", "Pure gypsum over the dry solids.", "1", "w_G"),
            Output("carbon_dioxide", "Carbon dioxide set free.", "kg/h", "m_CO2"),
            Output("oxidation_air", "Air to blow in.", "kg/h", "m_L"),
            Output("purge", "Waste water to hold the chloride.", "kg/h", "m_A"),
            Output("makeup_water", "Fresh water.", "kg/h", "m_F"),
        ),
        formulas=(
            "SO2 + CaCO3 + ½·O2 + 2·H2O → CaSO4·2H2O + CO2",
            "m_2 = η·m_1, n = m_2/64.06",
            "m_K = r_C·n·100.09/w_C",
            "m_G = 172.17·n, m_R = m_K − 100.09·n",
            "m_P = (m_G + m_R)/(1 − w_W), w_G = m_G/(m_G + m_R)",
            "m_CO2 = 44.01·n, m_L = f_L·n·16.00/0.2314",
            "m_A = m_Cl/w_Cl − w_W·m_P",
            "m_F = m_E + 36.03·n + w_W·m_P + m_A",
        ),
        assumptions=(
            "All the sulfite is oxidised to gypsum. Oxygen from the flue gas is not counted.",
            "Inert matter and limestone left over leave with the gypsum.",
            (
                "The moisture of the gypsum carries the chloride content of the liquid. When it carries enough, no "
                "purge is needed."
            ),
        ),
        limitations=(
            "Fly ash, magnesium and other salts are left out.",
            "The evaporation is an input: get it from mechanical/X-6107.",
            "Regulations on waste water and on the quality of gypsum are not part of this.",
        ),
        sources=(
            EPA,
            BALANCE,
        ),
        related=(
            "mechanical/X-6101",
            "mechanical/X-6105",
            "mechanical/X-6106",
            "mechanical/X-6107",
        ),
        formula=_formula,
    )
)
