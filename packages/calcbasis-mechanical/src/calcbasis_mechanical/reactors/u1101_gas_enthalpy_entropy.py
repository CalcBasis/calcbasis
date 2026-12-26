"""mechanical/U-1101 — ideal gas heat capacity, enthalpy and entropy."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ZERO, positive, temperature
from ._thermo import LIST, NAMES, NASA, NASA_R, SPECIES, check_temperature, enthalpy, entropy, heat_capacity

CALC_ID = "mechanical/U-1101"


def _formula(v, ctx):
    name, t = v["species"], v["temperature"] + ZERO
    check_temperature(CALC_ID, t)
    mass, formation = SPECIES[name][1], SPECIES[name][2]
    cp, h = heat_capacity(name, t), enthalpy(name, t)
    s = entropy(name, t) - NASA_R * math.log(v["pressure"])
    return {
        "heat_capacity": cp,
        "specific_heat": cp / mass,
        "enthalpy_molar": h / 1000.0,
        "enthalpy_rise": (h - formation) / 1000.0,
        "entropy_molar": s,
        "gibbs_molar": (h - t * s) / 1000.0,
        "isentropic_exponent": cp / (cp - NASA_R),
        "molar_mass": mass,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat capacity, enthalpy and entropy of an ideal gas (NASA polynomials)",
        version="1.0.0",
        summary=(
            "Heat capacity, enthalpy with the enthalpy of formation, entropy and Gibbs energy of 37 gases common "
            "in reactors, from 200 K to 6000 K, by the nine-coefficient equations of the NASA Glenn data."
        ),
        keywords=(
            "NASA polynomials",
            "ideal gas heat capacity",
            "enthalpy of formation",
            "gas entropy",
            "Gibbs energy of a gas",
            "NASA Glenn coefficients",
            "specific heat of gas at high temperature",
            "理想气体比热",
            "气体焓",
            "气体熵",
            "生成焓",
            "NASA多项式",
        ),
        inputs=(
            Param("species", f"Gas: {LIST}.", kind="choice", choices=NAMES),
            temperature("temperature", "Temperature.", "t"),
            positive(
                "pressure",
                "Absolute pressure, for the entropy.",
                "bar",
                "p",
                required=False,
                default=1.0,
                default_reason="standard pressure",
            ),
        ),
        outputs=(
            Output("heat_capacity", "Molar heat capacity at constant pressure.", "J/(mol*K)", "C_p"),
            Output("specific_heat", "Heat capacity per mass.", "kJ/(kg*K)", "c_p"),
            Output("enthalpy_molar", "Enthalpy; at 25 °C it is the enthalpy of formation.", "kJ/mol", "H"),
            Output("enthalpy_rise", "Enthalpy above that at 25 °C.", "kJ/mol", "H_s"),
            Output("entropy_molar", "Entropy at the pressure.", "J/(mol*K)", "S"),
            Output("gibbs_molar", "Gibbs energy H − T·S.", "kJ/mol", "G"),
            Output("isentropic_exponent", "Ratio of the heat capacities C_p/(C_p − R).", "1", "κ"),
            Output("molar_mass", "Molar mass.", "g/mol", "M"),
        ),
        formulas=(
            "C_p/R = a_1/T² + a_2/T + a_3 + a_4·T + a_5·T² + a_6·T³ + a_7·T⁴",
            "H/(R·T) = −a_1/T² + a_2·ln T/T + a_3 + a_4·T/2 + a_5·T²/3 + a_6·T³/4 + a_7·T⁴/5 + b_1/T",
            "S/R = −a_1/(2·T²) − a_2/T + a_3·ln T + a_4·T + a_5·T²/2 + a_6·T³/3 + a_7·T⁴/4 + b_2 − ln(p/1 bar)",
        ),
        assumptions=("Ideal gases: heat capacity, enthalpy and entropy of each gas do not depend on the pressure.",),
        limitations=(
            (
                "At high pressure real gases deviate; near the dew point or above about 10 bar with polar gases check "
                "with an equation of state."
            ),
            "Only the gases of the list are known, between 200 K and 6000 K.",
        ),
        sources=(NASA,),
        related=(
            "mechanical/U-1102",
            "mechanical/U-1201",
            "mechanical/U-1105",
            "mechanical/P-124",
        ),
        formula=_formula,
    )
)
