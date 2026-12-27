"""mechanical/Y-8007 — hardness of martensite after low tempering."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TEMPER_JP, bisect, one_of, scope_error

CALC_ID = "mechanical/Y-8007"


ENERGY = {"carbon": 91.0e3, "chromium_molybdenum": 98.0e3, "nickel_chromium_molybdenum": 103.0e3}  # J/mol
FREQUENCY = 5.7e-6  # m²/s
GAS = 8.314462618
GPA = 1000.0 / 9.80665  # kgf/mm² per GPa
LOW, HIGH = 20.0, 400.0


def _formula(v, ctx):
    quenched = (1.75 + 8.2 * math.sqrt(v["carbon"])) * GPA
    energy, seconds = ENERGY[v["steel"]], 3600.0 * v["time"]

    def area(temperature):
        return FREQUENCY * math.exp(-energy / (GAS * (temperature + 273.15))) * seconds

    def share(temperature):
        # before the maximum of the curve nothing has softened yet
        return 1.0 - 0.0052 * max(0.0, 18.0 + math.log10(area(temperature))) ** 2

    if one_of(CALC_ID, v, ("temperature", "wanted_hardness")) == "temperature":
        temperature = v["temperature"]
        if share(temperature) <= 0.0:
            raise scope_error(CALC_ID, "the time is far too long for the equation.", "Use hours, not months.")
    else:
        wanted = v["wanted_hardness"] / quenched
        if not share(HIGH) <= wanted <= share(LOW) or wanted >= 1.0:
            raise scope_error(
                CALC_ID, "tempering between 20 and 400 °C does not give this hardness.", "Check carbon and hardness."
            )
        temperature = bisect(lambda x: wanted - share(x), LOW, HIGH)
    kept = share(temperature)
    if v["carbon"] < 0.2 or v["carbon"] > 0.55:
        ctx.warn("unusual_carbon", "The equation was drawn from steels with about 0.2 to 0.55 % carbon.")
    return {
        "quenched_hardness": quenched,
        "hardness": kept * quenched,
        "share": kept,
        "diffusion_area": area(temperature),
        "tempering_temperature": temperature,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hardness of martensite after low tempering",
        version="1.0.1",
        summary="Hardness of a fully hardened carbon or low alloy steel after tempering below 400 °C from its carbon and the diffusion path of the carbon, or the temperature for a wanted hardness.",
        keywords=(
            "tempering",
            "hardness after tempering",
            "martensite hardness",
            "tempering temperature",
            "回火硬度",
            "回火温度",
            "马氏体硬度",
            "低温回火",
        ),
        inputs=(
            Param(
                "carbon",
                "Carbon of the steel.",
                unit="percent",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.8,
            ),
            Param(
                "steel",
                "Kind of steel, which sets the activation energy.",
                kind="choice",
                choices=("carbon", "chromium_molybdenum", "nickel_chromium_molybdenum"),
                required=False,
                default="carbon",
                default_reason="plain carbon steel",
            ),
            Param(
                "temperature",
                "Tempering temperature. Give this or wanted_hardness.",
                unit="degC",
                symbol="T",
                required=False,
                hard_max=400.0,
                hard_min=20.0,
            ),
            Param(
                "wanted_hardness",
                "Vickers hardness wanted.",
                unit="kgf/mm**2",
                symbol="HV_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "time",
                "Tempering time.",
                unit="h",
                symbol="t",
                required=False,
                default=1.0,
                default_reason="common tempering time",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("quenched_hardness", "Hardness of the martensite before any tempering.", "kgf/mm**2", "HV_q"),
            Output("hardness", "Hardness after tempering.", "kgf/mm**2", "HV"),
            Output("share", "Hardness over the hardness before tempering.", "1", "H_s"),
            Output("diffusion_area", "Diffusion coefficient of carbon times time.", "m**2", "S_d"),
            Output("tempering_temperature", "Tempering temperature.", "degC", "T_t"),
        ),
        formulas=(
            "HV_q = 1.75 + 8.2·√C (GPa)",
            "S_d = D_0·exp(−Q/(R·T))·t",
            "H_s = 1 − 0.0052·(18 + lg S_d)²",
            "HV = H_s·HV_q",
        ),
        assumptions=("The steel was fully martensitic after quenching and holds little retained austenite.",),
        limitations=(
            "Above 400 °C cementite coarsens and alloy carbides form, so the equation stops there.",
            "The quenched hardness is that of martensite that has not tempered itself during cooling; a real quench often measures lower.",
        ),
        sources=(TEMPER_JP,),
        related=(
            "mechanical/Y-8006",
            "mechanical/Y-8001",
            "mechanical/M-1102",
        ),
        formula=_formula,
    )
)
