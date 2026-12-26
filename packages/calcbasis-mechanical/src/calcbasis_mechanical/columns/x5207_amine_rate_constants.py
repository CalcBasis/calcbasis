"""mechanical/X-5207 — rate of carbon dioxide with amines."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import ZERO, positive, scope_error, value_error

CALC_ID = "mechanical/X-5207"


BLAUWHOFF = Source(
    title="A study on the reaction between CO2 and alkanolamines in aqueous solutions",
    publisher="P. M. M. Blauwhoff, G. F. Versteeg, W. P. M. van Swaaij, Chemical Engineering Science 38, 1411-1429",
    year=1983,
    license_status="method_cited",
    url="https://ris.utwente.nl/ws/files/6562847/Blauwhoff83study.pdf",
    note="Equations 8, 13 and 21, Tables 3, 4 and 9, results for TEA and MDEA. The equations for MEA and dea_hikita are those of Hikita and others (1977) as given there.",
)
# k_2 in L/(mol·s); k_W, k_B and k_A in L²/(mol²·s), at 25 °C
CARBAMATE = {"dea": (5800.0, 5.34, 7.05e4, 228.0), "dipa": (5300.0, 0.813, 4.17e4, 144.6)}
TERTIARY = {"tea": 2.9, "mdea": 4.8}
# Temperatures and concentrations of the tests
TESTS = {
    "mea": (5.6, 35.4, 0.015, 4.8),
    "dea_hikita": (5.8, 40.3, 0.174, 0.719),
    "dea": (24.0, 26.0, 0.393, 2.308),
    "dipa": (24.0, 26.0, 0.334, 2.905),
    "tea": (24.0, 26.0, 0.523, 1.891),
    "mdea": (24.0, 26.0, 0.45, 1.63),
}


def _formula(v, ctx):
    amine, strength, ions = v["amine"], v["amine_concentration"], v["hydroxide"]
    kelvin = v["temperature"] + ZERO
    coldest, hottest, weakest, strongest = TESTS[amine]
    if amine in CARBAMATE or amine in TERTIARY:
        if not coldest <= v["temperature"] <= hottest:
            raise scope_error(
                CALC_ID,
                f"the constants for {amine} hold at 25 °C only.",
                "For DEA choose dea_hikita; else find other tests.",
            )
    elif not coldest <= v["temperature"] <= hottest:
        ctx.warn("temperature", f"Outside of the tests from {coldest:g} to {hottest:g} °C.")
    if amine in CARBAMATE:
        if v["water"] is None:
            raise value_error(CALC_ID, "the concentration of water is missing.", "About 50 mol/L for 1 mol/L of amine.")
        zwitterion, water, base, own_base = CARBAMATE[amine]
        bases = water * v["water"] + base * ions + own_base * strength
        part = strength / (1.0 / zwitterion + 1.0 / bases)
    elif amine in TERTIARY:
        part = TERTIARY[amine] * strength
    elif amine == "mea":
        part = 10.0 ** (10.99 - 2152.0 / kelvin) * strength
    else:
        part = 10.0 ** (12.41 - 2775.0 / kelvin) * strength**2
    if not weakest <= strength <= strongest:
        ctx.warn("concentration", f"Outside of the tests with {weakest:g} to {strongest:g} mol/L of amine.")
    hydroxide = 10.0 ** (13.635 - 2895.0 / kelvin)
    whole = part + hydroxide * ions
    return {
        "overall_constant": whole,
        "amine_part": part,
        "hydroxide_part": hydroxide * ions,
        "second_order_constant": part / strength,
        "hydroxide_constant": hydroxide,
        "half_life": 1000.0 * math.log(2.0) / whole,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rate constants of carbon dioxide with amines in water: MEA, DEA, DIPA, TEA and MDEA",
        version="1.0.0",
        summary=(
            "How fast dissolved carbon dioxide reacts with an amine solution: the overall rate constant of the "
            "first order, the share of the amine and of the hydroxide, for the enhancement of the absorption."
        ),
        keywords=(
            "CO2 amine rate constant",
            "MEA kinetics carbon dioxide",
            "DEA zwitterion mechanism",
            "MDEA CO2 reaction rate",
            "DIPA TEA kinetics",
            "pseudo first order rate constant amine",
            "二氧化碳 醇胺 反应速率常数",
            "MEA 反应速率",
            "MDEA 二氧化碳 动力学",
            "两性离子机理",
            "胺液 吸收 反应速率",
        ),
        inputs=(
            Param(
                "amine",
                "The amine. dea_hikita is the older correlation of second order for diethanolamine, for other temperatures than 25 °C.",
                kind="choice",
                choices=("mea", "dea", "dea_hikita", "dipa", "tea", "mdea"),
            ),
            Param(
                "temperature",
                "Temperature of the solution.",
                unit="degC",
                symbol="t",
                hard_min=0.0,
                hard_max=100.0,
                default=25.0,
                default_reason="temperature of the tests",
            ),
            positive(
                "amine_concentration",
                "Free amine in the solution, without the part that has already reacted.",
                "mol/L",
                "c_A",
                hard_max=20.0,
            ),
            Param(
                "hydroxide",
                "Hydroxide ions in the solution.",
                unit="mol/L",
                symbol="c_OH",
                hard_min=0.0,
                hard_max=20.0,
                default=0.0,
                default_reason="left out",
            ),
            positive(
                "water",
                "Water in the solution. Needed for dea and dipa.",
                "mol/L",
                "c_W",
                hard_max=56.0,
                required=False,
            ),
        ),
        outputs=(
            Output("overall_constant", "Overall rate constant of the first order.", "1/s", "k_ov"),
            Output("amine_part", "Part of the amine.", "1/s", "k_a"),
            Output("hydroxide_part", "Part of the hydroxide.", "1/s", "k_h"),
            Output("second_order_constant", "Part of the amine over its concentration.", "L/(mol*s)", "k_2a"),
            Output("hydroxide_constant", "Rate constant of the second order with hydroxide.", "L/(mol*s)", "k_OH"),
            Output("half_life", "Time in which half of the dissolved gas reacts.", "ms", "t_h"),
        ),
        formulas=(
            "k_ov = k_a + k_h, t_h = 1000·ln 2/k_ov",
            "k_h = k_OH·c_OH, log₁₀ k_OH = 13.635 − 2895/T",
            "mea: log₁₀ (k_a/c_A) = 10.99 − 2152/T",
            "dea_hikita: log₁₀ (k_a/c_A²) = 12.41 − 2775/T",
            "dea, dipa: k_a = c_A/(1/k_2 + 1/S), S = k_W·c_W + k_B·c_OH + k_A·c_A",
            "dea: k_2 = 5800, k_W = 5.34, k_B = 70500, k_A = 228; dipa: 5300, 0.813, 41700, 144.6",
            "tea: k_a = 2.9·c_A; mdea: k_a = 4.8·c_A",
            "k_2a = k_a/c_A; T = t + 273.15 K, concentrations in mol/L, time in s",
        ),
        assumptions=(
            (
                "Forward reaction only, with a fresh or lightly loaded solution. The amine is in excess, so its "
                "concentration stays the same through the film."
            ),
            (
                "MEA, DEA and DIPA form a carbamate through a zwitterion that gives its proton to water, hydroxide or "
                "amine. TEA and MDEA only help the water to react."
            ),
        ),
        limitations=(
            (
                "The values of the literature scatter: at 25 °C from about 5700 to 8400 L/(mol·s) for MEA, and some "
                "for DEA are two to three times those here. Take a margin."
            ),
            (
                "For dea and dipa the source gives k_2 only as a lower limit. With that limit the equation meets the "
                "26 tests with DEA and the 30 tests with DIPA of the source within about 4 % on average."
            ),
            (
                "At the temperature of real absorbers the constants for DEA, DIPA, TEA and MDEA must come from other "
                "tests."
            ),
        ),
        sources=(BLAUWHOFF,),
        related=(
            "mechanical/X-5203",
            "mechanical/X-5201",
            "mechanical/X-6001",
            "mechanical/X-5204",
        ),
        formula=_formula,
    )
)
