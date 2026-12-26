"""mechanical/X-1501 — Henry constants in other units."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import R_GAS, ZERO, one_of, own, positive, temperature, value_error

CALC_ID = "mechanical/X-1501"


HENRY = own(
    "Definitions of the Henry constant",
    "Every form is a ratio of pressure and amount dissolved at equilibrium; they follow from each other for a dilute "
    "solution and an ideal gas.",
)
FORMS = (
    "solubility_constant",
    "volatility_constant",
    "mole_fraction_constant",
    "dimensionless_constant",
    "molality_constant",
    "slope",
)


def _formula(v, ctx):
    name = one_of(CALC_ID, v, *FORMS)
    value, t = v[name], v["temperature"] + ZERO
    if t <= 0.0:
        raise value_error(CALC_ID, "the temperature is absolute zero.", "Check the temperature.")
    moles = v["solvent_density"] / v["solvent_molar_mass"] * 1000.0  # mol/m³
    volatility = {
        "solubility_constant": 1.0 / value,
        "volatility_constant": value,
        "mole_fraction_constant": value * 1000.0 / moles,
        "dimensionless_constant": value * R_GAS * t,
        "molality_constant": 1000.0 / (value * v["solvent_density"]),
        "slope": value * v["pressure"] * 1000.0 / moles,
    }[name]
    whole = volatility * moles / 1000.0
    return {
        "converted_solubility": 1.0 / volatility,
        "converted_volatility": volatility,
        "converted_mole_fraction": whole,
        "converted_dimensionless": volatility / (R_GAS * t),
        "converted_molality": 1000.0 / (volatility * v["solvent_density"]),
        "converted_slope": whole / v["pressure"],
        "bunsen": R_GAS * ZERO / volatility,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Henry constant converted between its six usual definitions",
        version="1.0.0",
        summary=(
            "Converts a Henry constant given as solubility, volatility, pressure over mole fraction, "
            "dimensionless ratio of concentrations, molality over pressure or slope of the equilibrium line into "
            "all the others, for any solvent."
        ),
        keywords=(
            "Henry constant unit conversion",
            "Henry law constant definitions",
            "dimensionless Henry constant",
            "Henry constant atm per mole fraction",
            "Henry solubility to volatility",
            "equilibrium line slope from Henry constant",
            "亨利常数换算",
            "亨利系数单位",
            "无量纲亨利常数",
            "亨利常数定义",
            "溶解度系数",
            "相平衡常数 m 换算",
        ),
        inputs=(
            positive(
                "solubility_constant",
                "Dissolved concentration over partial pressure.",
                "mol/(m**3*Pa)",
                "H_c",
                required=False,
            ),
            positive(
                "volatility_constant",
                "Partial pressure over dissolved concentration.",
                "Pa*m**3/mol",
                "H_v",
                required=False,
            ),
            positive(
                "mole_fraction_constant",
                "Partial pressure over mole fraction in the liquid.",
                "kPa",
                "H_x",
                required=False,
            ),
            positive(
                "dimensionless_constant",
                "Concentration in the gas over that in the liquid.",
                "1",
                "H_d",
                required=False,
            ),
            positive(
                "molality_constant",
                "Moles per kilogram of solvent over partial pressure.",
                "mol/(kg*kPa)",
                "H_b",
                required=False,
            ),
            positive(
                "slope", "Slope m of the equilibrium line y = m·x at the total pressure.", "1", "m", required=False
            ),
            temperature("temperature", "Temperature the constant holds for.", "t"),
            positive(
                "pressure",
                "Absolute total pressure, for the slope.",
                "kPa",
                "P",
                default=101.325,
                default_reason="normal atmosphere",
            ),
            positive(
                "solvent_density", "Density of the solvent.", "kg/m**3", "ρ_s", default=1000.0, default_reason="water"
            ),
            positive(
                "solvent_molar_mass",
                "Molar mass of the solvent.",
                "g/mol",
                "M_s",
                default=18.015,
                default_reason="water",
            ),
        ),
        outputs=(
            Output("converted_solubility", "Dissolved concentration over partial pressure.", "mol/(m**3*Pa)", "C_c"),
            Output("converted_volatility", "Partial pressure over dissolved concentration.", "Pa*m**3/mol", "C_v"),
            Output("converted_mole_fraction", "Partial pressure over mole fraction in the liquid.", "kPa", "C_x"),
            Output("converted_dimensionless", "Concentration in the gas over that in the liquid.", "1", "C_d"),
            Output("converted_molality", "Moles per kilogram of solvent over partial pressure.", "mol/(kg*kPa)", "C_b"),
            Output("converted_slope", "Slope of the equilibrium line y = m·x.", "1", "C_m"),
            Output(
                "bunsen",
                (
                    "Bunsen coefficient: volume of gas at 0 °C and 101.325 kPa dissolved by a volume of liquid at a "
                    "partial pressure of 101.325 kPa."
                ),
                "1",
                "β_B",
            ),
        ),
        formulas=(
            "C_v = 1/C_c",
            "C_x = C_v·ρ_s/M_s",
            "C_d = C_v/(R·T)",
            "C_b = C_c/ρ_s",
            "C_m = C_x/P",
            "β_B = C_c·R·273.15 K",
        ),
        assumptions=(
            "A dilute solution: the dissolved substance changes neither volume nor moles of the liquid.",
            "The gas is ideal.",
        ),
        limitations=(
            (
                "Tables name different quantities the Henry constant: look at the units first, and whether a larger "
                "number means more or less soluble."
            ),
            (
                "For substances that react with the solvent, such as ammonia or sulfur dioxide in water, a constant "
                "can mean the molecule alone or all of its forms."
            ),
            "The change with temperature is not covered: see mechanical/X-1502 for water.",
        ),
        sources=(HENRY,),
        related=(
            "mechanical/X-1502",
            "mechanical/X-5101",
            "mechanical/X-5102",
            "mechanical/X-6303",
        ),
        formula=_formula,
    )
)
