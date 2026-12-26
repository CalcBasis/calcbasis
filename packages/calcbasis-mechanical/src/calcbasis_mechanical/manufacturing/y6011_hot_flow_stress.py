"""mechanical/Y-6011 — hot flow stress from temperature and strain rate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ZENER, scope_error

CALC_ID = "mechanical/Y-6011"


GAS = 8.314462618


def _formula(v, ctx):
    hot = v["temperature"] + 273.15
    energy = v["activation_energy"] * 1000.0 / GAS
    log_z = math.log(v["strain_rate"]) + energy / hot
    power = (log_z - math.log(v["rate_constant"])) / v["stress_exponent"]
    if power > 300.0:
        raise scope_error(CALC_ID, "the law gives an absurd stress here.", "Check the constants and their units.")
    level = math.asinh(math.exp(power))
    if level == 0.0:
        raise scope_error(CALC_ID, "the law gives no stress here.", "Check the constants and their units.")
    stress = level / v["stress_factor"]
    rate = math.tanh(level) / (v["stress_exponent"] * level)
    if v["temperature"] < 0.4 * 1500.0:
        ctx.warn("not_hot", "Below about 600 °C steel is not in the range of hot forming, where this law holds.")
    return {
        "flow_stress": stress,
        "log_z": log_z,
        "rate_sensitivity": rate,
        "temperature_slope": -rate * stress * energy / hot**2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hot flow stress from temperature and strain rate",
        version="1.0.0",
        summary="Flow stress of a metal in hot forming from the Zener-Hollomon parameter and the hyperbolic sine law, with its sensitivity to strain rate and temperature.",
        keywords=(
            "flow stress",
            "hot forming",
            "Zener-Hollomon",
            "hyperbolic sine",
            "strain rate sensitivity",
            "流动应力",
            "热变形抗力",
            "应变速率",
            "激活能",
        ),
        inputs=(
            Param(
                "temperature",
                "Temperature of the metal.",
                unit="degC",
                symbol="T",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param("strain_rate", "Strain rate.", unit="1/s", symbol="ε̇", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "activation_energy",
                "Activation energy of hot deformation.",
                unit="kJ/mol",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rate_constant", "Constant A of the law.", unit="1/s", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "stress_factor",
                "Constant α of the law.",
                unit="1/MPa",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("stress_exponent", "Exponent n of the law.", symbol="n", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("flow_stress", "Flow stress.", "MPa", "σ"),
            Output("log_z", "Natural logarithm of the Zener-Hollomon parameter in 1/s.", "1", "ln Z"),
            Output("rate_sensitivity", "Relative rise of the stress per relative rise of the strain rate.", "1", "m"),
            Output("temperature_slope", "Change of the stress per kelvin.", "MPa/K", "s_T"),
        ),
        formulas=(
            "Z = ε̇·exp(Q/(R·T))",
            "σ = (1/α)·arsinh((Z/A)^(1/n))",
            "m = tanh(α·σ)/(n·α·σ)",
            "s_T = −m·σ·Q/(R·T²)",
        ),
        assumptions=(
            "The stress does not depend on the strain, as in the steady state after recrystallisation.",
            "Heating by the deformation itself is included in the temperature that you give.",
        ),
        limitations=(
            "The constants hold only for the steel, the strain and the range of temperature and strain rate of the tests behind them.",
            "α must be in 1/MPa and A in 1/s; mixed units give absurd results.",
        ),
        sources=(ZENER,),
        related=(
            "mechanical/Y-6001",
            "mechanical/Y-6005",
            "mechanical/Y-6103",
        ),
        formula=_formula,
    )
)
