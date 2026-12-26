"""mechanical/X-6101 — alkali and blowdown of an acid gas scrubber."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import inner_fraction, positive

CALC_ID = "mechanical/X-6101"


EPA = Source(
    title="EPA Air Pollution Control Cost Manual, section 5.2, chapter 1: Wet Scrubbers for Acid Gas",
    publisher="U.S. Environmental Protection Agency (EPA)",
    year=2002,
    license_status="method_cited",
    url="https://www.epa.gov/sites/default/files/2020-07/documents/cs5-2ch1.pdf",
    note="Method and worked example for hydrogen chloride (alkali, salt and waste water).",
)

HY, OX, CA, NI, FL, NA, SU, CL = 1.008, 15.999, 12.011, 14.007, 18.998, 22.990, 32.06, 35.45

# molar mass, equivalents per mole, mass of salt per mole of acid
ACIDS = {
    "HCl": (HY + CL, 1, NA + CL),
    "HF": (HY + FL, 1, NA + FL),
    "HNO3": (HY + NI + 3 * OX, 1, NA + NI + 3 * OX),
    "SO2 to sulfite": (SU + 2 * OX, 2, 2 * NA + SU + 3 * OX),
    "SO2 to sulfate": (SU + 2 * OX, 2, 2 * NA + SU + 4 * OX),
    "H2SO4": (2 * HY + SU + 4 * OX, 2, 2 * NA + SU + 4 * OX),
}
# molar mass, equivalents per mole
ALKALIS = {"NaOH": (NA + OX + HY, 1), "Na2CO3": (2 * NA + CA + 3 * OX, 2), "Na2O": (2 * NA + OX, 2)}


def _formula(v, ctx):
    mass, equivalents, salt_mass = ACIDS[v["acid"]]
    base_mass, base_equivalents = ALKALIS[v["alkali"]]
    moles = v["gas_flow"] * v["inlet_fraction"] * v["removal"]
    base = v["excess"] * moles * equivalents * base_mass / base_equivalents
    solution = base / v["alkali_strength"]
    salt = moles * salt_mass
    waste = salt / v["salt_limit"]
    fresh = v["evaporation"] + waste - salt - (solution - base)
    if fresh < 0.0:
        ctx.warn("too_much_water", "The alkali solution brings more water than leaves; the waste water will be more.")
        waste, fresh = waste - fresh, 0.0
    if v["acid"] == "HF":
        ctx.warn(
            "fluoride",
            "Sodium fluoride dissolves far less than the other salts: check the salt limit against its solubility.",
        )
    out = {
        "acid_moles": moles,
        "acid_mass": moles * mass,
        "alkali_mass": base,
        "solution_mass": solution,
        "salt_mass": salt,
        "blowdown": waste,
        "makeup_water": fresh,
    }
    if v["operating_hours"] is not None:
        out["alkali_per_year"] = base * v["operating_hours"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Acid gas scrubber: alkali, salt and blowdown",
        version="1.0.0",
        summary=(
            "Alkali that a wet scrubber for hydrogen chloride, hydrogen fluoride, nitric acid, sulfur dioxide or "
            "sulfuric acid needs, the salt that forms, and the waste water and make-up water that keep the salt "
            "below a limit."
        ),
        keywords=(
            "caustic scrubber consumption",
            "acid gas scrubber caustic",
            "scrubber blowdown",
            "HCl scrubber NaOH",
            "SO2 scrubber caustic consumption",
            "scrubber make-up water",
            "碱洗塔 碱耗",
            "酸性气体洗涤",
            "碱液洗涤 排污量",
            "氯化氢 吸收 氢氧化钠",
            "二氧化硫 碱洗",
        ),
        inputs=(
            positive("gas_flow", "Gas flow into the scrubber.", "kmol/h", "G"),
            Param(
                "acid",
                "Acid gas to be removed; SO2 ends as sulfite or, with oxygen, as sulfate.",
                kind="choice",
                choices=tuple(ACIDS),
            ),
            inner_fraction("inlet_fraction", "Mole fraction of the acid gas in the gas.", "y_1"),
            Param("removal", "Share that is removed.", symbol="η", hard_min=0.0, hard_min_exclusive=True, hard_max=1.0),
            Param(
                "alkali",
                "Alkali: sodium hydroxide, sodium carbonate, or counted as sodium oxide.",
                kind="choice",
                choices=tuple(ALKALIS),
            ),
            Param(
                "excess",
                "Alkali used over the one for the acid, for carbon dioxide and losses.",
                symbol="f_A",
                default=1.0,
                default_reason="acid gas only",
                hard_min=1.0,
                hard_max=10.0,
            ),
            Param(
                "alkali_strength",
                "Mass share of the alkali in the bought solution.",
                symbol="w_A",
                default=1.0,
                default_reason="pure alkali",
                hard_min=0.01,
                hard_max=1.0,
            ),
            Param(
                "salt_limit",
                "Highest mass share of dissolved salt in the circulating liquid.",
                symbol="w_S",
                hard_min=0.001,
                hard_max=0.4,
            ),
            Param(
                "evaporation",
                "Water that evaporates into the gas.",
                unit="kg/h",
                symbol="m_E",
                default=0.0,
                default_reason="gas enters saturated",
                hard_min=0.0,
            ),
            positive("operating_hours", "Operating hours per year.", "h", "τ_a", required=False),
        ),
        outputs=(
            Output("acid_moles", "Acid gas removed.", "kmol/h", "n_A"),
            Output("acid_mass", "The same as mass.", "kg/h", "m_A"),
            Output("alkali_mass", "Alkali, as pure substance.", "kg/h", "m_B"),
            Output("solution_mass", "Alkali solution.", "kg/h", "m_L"),
            Output("salt_mass", "Salt that forms.", "kg/h", "m_S"),
            Output("blowdown", "Waste water with the salt.", "kg/h", "m_W"),
            Output("makeup_water", "Fresh water.", "kg/h", "m_F"),
            Output("alkali_per_year", "Alkali per year.", "t", "m_a"),
        ),
        formulas=(
            "n_A = G·y_1·η, m_A = n_A·M_A",
            "m_B = f_A·n_A·z·M_B/z_B",
            "m_S = n_A·M_S/n_S",
            "m_W = m_S/w_S",
            "m_F = m_E + m_W − m_S − (m_L − m_B), m_L = m_B/w_A",
            "m_a = m_B·τ_a",
        ),
        assumptions=(
            "The acid reacts completely: z equivalents per mole of acid, z_B per mole of alkali.",
            "The salt leaves only with the waste water. Salt from excess alkali is not counted.",
            "The small amount of water from the reaction is left out.",
        ),
        limitations=(
            "Carbon dioxide in flue gas uses up alkali above a pH of about 8; allow for it with excess.",
            "Droplets that leave with the gas carry salt out as well.",
            "Sulfite needs oxygen from the waste water plant; many plants oxidise it to sulfate.",
            "The packing or the nozzles are sized elsewhere: mechanical/S-4107, mechanical/X-5203.",
        ),
        sources=(EPA,),
        related=(
            "mechanical/X-6103",
            "mechanical/X-5203",
            "mechanical/X-6107",
            "mechanical/S-4107",
            "mechanical/X-5005",
        ),
        formula=_formula,
    )
)
