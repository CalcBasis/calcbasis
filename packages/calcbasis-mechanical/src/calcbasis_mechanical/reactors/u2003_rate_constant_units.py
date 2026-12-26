"""mechanical/U-2003 — rate constant in other units."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GAS_CONSTANT, ZERO, missing, own, positive, temperature

CALC_ID = "mechanical/U-2003"


TIME = {"s": 1.0, "min": 60.0, "h": 3600.0}
AMOUNT = {"mol": 1.0, "kmol": 1000.0}
VOLUME = {"L": 1e-3, "m3": 1.0, "cm3": 1e-6}
MASS = {"kg_catalyst": 1.0, "g_catalyst": 1e-3}
MOLAR = {"mol/L": 1000.0, "kmol/m3": 1000.0, "mol/m3": 1.0, "mol/cm3": 1e6}
PRESSURE = {"Pa": 1.0, "kPa": 1e3, "bar": 1e5, "atm": 101325.0, "mmHg": 101325.0 / 760.0}


def _formula(v, ctx):
    def concentration(unit):
        """One unit in mol/m³."""
        if unit in MOLAR:
            return MOLAR[unit]
        if v["temperature"] is None:
            if v["from_concentration"] in PRESSURE and v["to_concentration"] in PRESSURE:
                return PRESSURE[unit]
            raise missing(CALC_ID, "pressure and concentration are linked by the temperature.", "Give temperature.")
        return PRESSURE[unit] / (GAS_CONSTANT * (v["temperature"] + ZERO))

    def rate(side):
        """One unit of the rate in mol/(m³·s), or in mol/(kg·s) if both are per catalyst mass."""
        basis = v[f"{side}_basis"]
        unit = AMOUNT[v[f"{side}_amount"]] / TIME[v[f"{side}_time"]]
        if basis in VOLUME:
            return unit / VOLUME[basis]
        if v["from_basis"] in MASS and v["to_basis"] in MASS:
            return unit / MASS[basis]
        if v["bulk_density"] is None:
            raise missing(CALC_ID, "volume and catalyst mass are linked by the bulk density.", "Give bulk_density.")
        return unit / MASS[basis] * v["bulk_density"]

    size = concentration(v["from_concentration"]) / concentration(v["to_concentration"])
    speed = rate("from") / rate("to")
    factor = speed / size ** v["order"]
    return {
        "rate_constant_result": v["rate_constant"] * factor,
        "factor": factor,
        "concentration_ratio": size,
        "rate_ratio": speed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rate constant in other units: concentration, pressure, volume or catalyst mass",
        version="1.0.0",
        summary=(
            "Converts a rate constant of any order between concentrations and partial pressures, between a rate "
            "per reactor volume and per catalyst mass, and between units of amount and time."
        ),
        keywords=(
            "rate constant units",
            "rate constant conversion",
            "Kp based rate constant",
            "rate per catalyst mass",
            "partial pressure rate constant",
            "速率常数换算",
            "速率常数单位",
            "分压基速率常数",
            "催化剂质量基",
            "反应速率单位",
        ),
        inputs=(
            positive("rate_constant", "Rate constant as a number in the units that follow.", "1", "k_a"),
            Param("order", "Total order of the reaction.", unit="1", symbol="n", hard_min=-4.0, hard_max=6.0),
            Param(
                "from_concentration",
                "Unit of the concentration or of the partial pressure in the given rate law.",
                kind="choice",
                choices=("mol/L", "kmol/m3", "mol/m3", "mol/cm3", "Pa", "kPa", "bar", "atm", "mmHg"),
            ),
            Param(
                "from_basis",
                "Basis of the given rate.",
                kind="choice",
                choices=("L", "m3", "cm3", "kg_catalyst", "g_catalyst"),
                default="L",
                default_reason="rate per volume",
            ),
            Param(
                "from_amount",
                "Unit of the amount in the given rate.",
                kind="choice",
                choices=("mol", "kmol"),
                default="mol",
                default_reason="usual unit",
            ),
            Param(
                "from_time",
                "Unit of the time in the given rate.",
                kind="choice",
                choices=("s", "min", "h"),
                default="s",
                default_reason="usual unit",
            ),
            Param(
                "to_concentration",
                "Unit of the concentration or of the partial pressure in the wanted rate law.",
                kind="choice",
                choices=("mol/L", "kmol/m3", "mol/m3", "mol/cm3", "Pa", "kPa", "bar", "atm", "mmHg"),
            ),
            Param(
                "to_basis",
                "Basis of the wanted rate.",
                kind="choice",
                choices=("L", "m3", "cm3", "kg_catalyst", "g_catalyst"),
                default="L",
                default_reason="rate per volume",
            ),
            Param(
                "to_amount",
                "Unit of the amount in the wanted rate.",
                kind="choice",
                choices=("mol", "kmol"),
                default="mol",
                default_reason="usual unit",
            ),
            Param(
                "to_time",
                "Unit of the time in the wanted rate.",
                kind="choice",
                choices=("s", "min", "h"),
                default="s",
                default_reason="usual unit",
            ),
            temperature(
                "temperature", "Temperature, to change between concentration and partial pressure.", "t", required=False
            ),
            positive(
                "bulk_density",
                "Catalyst mass per reactor volume, to change between volume and catalyst mass.",
                "kg/m**3",
                "ρ_b",
                required=False,
            ),
        ),
        outputs=(
            Output("rate_constant_result", "Rate constant in the wanted units.", "1", "k_b"),
            Output("factor", "Wanted over given rate constant.", "1", "f_k"),
            Output("concentration_ratio", "Given over wanted unit of concentration.", "1", "f_C"),
            Output("rate_ratio", "Given over wanted unit of the rate.", "1", "f_r"),
        ),
        formulas=(
            "r = k·C^n in both units: k_b = k_a·f_k, f_k = f_r/f_C^n",
            "C = p/(R·T): 1 Pa stands for 1/(R·T) mol/m³",
            "r_V = ρ_b·r_m",
        ),
        assumptions=("The rate law is a power law, and the gas is ideal.",),
        limitations=(
            (
                "With several reactants the order is the sum of all orders, and all concentrations must be in the "
                "same unit."
            ),
            (
                "A rate constant for partial pressures changes with the temperature also through R·T. Convert before "
                "the activation energy is taken from it."
            ),
        ),
        sources=(
            own(
                "Units of a power law",
                "The rate itself does not depend on the units; this gives the factor of the rate constant.",
            ),
        ),
        related=(
            "mechanical/U-2001",
            "mechanical/U-2004",
            "mechanical/U-2201",
            "mechanical/U-3206",
        ),
        formula=_formula,
    )
)
