"""mechanical/U-1201 — equilibrium constant from Gibbs energies."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import ZERO, bisect, temperature
from ._thermo import (
    LOW,
    NASA,
    check_temperature,
    log_equilibrium,
    reaction_enthalpy,
    reaction_gibbs,
    reaction_rows,
    species_params,
)

CALC_ID = "mechanical/U-1201"


def _formula(v, ctx):
    rows = reaction_rows(CALC_ID, v, 6)
    t = v["temperature"] + ZERO
    check_temperature(CALC_ID, t)
    log = log_equilibrium(rows, t)
    heat = reaction_enthalpy(rows, t)
    free = reaction_gibbs(rows, t)
    out = {
        "log_constant": log,
        "reaction_heat": heat / 1000.0,
        "reaction_entropy": (heat - free) / t,
        "reaction_gibbs_energy": free / 1000.0,
        "mole_change": sum(nu for _, _, nu in rows),
    }
    if abs(log) < 690.0:
        out["equilibrium_constant"] = math.exp(log)
    a, b = log_equilibrium(rows, LOW), log_equilibrium(rows, 3000.0)
    if a * b < 0.0:
        out["unity_temperature"] = (
            bisect(lambda x: log_equilibrium(rows, x) * (1.0 if b > 0.0 else -1.0), LOW, 3000.0) - ZERO
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equilibrium constant of a gas reaction from Gibbs energies",
        version="1.0.0",
        summary=(
            "Heat, entropy and Gibbs energy of a gas reaction at any temperature and its equilibrium constant, "
            "from the NASA Glenn data of 37 gases, with the temperature at which the equilibrium constant is 1."
        ),
        keywords=(
            "equilibrium constant",
            "Gibbs energy of reaction",
            "standard free energy",
            "Kp from thermodynamic data",
            "reaction entropy",
            "equilibrium of gas reaction",
            "平衡常数",
            "吉布斯自由能",
            "反应熵",
            "标准自由能变",
            "气相反应平衡",
        ),
        inputs=(
            *species_params(6, 2),
            temperature("temperature", "Temperature.", "t"),
        ),
        outputs=(
            Output("equilibrium_constant", "Equilibrium constant with partial pressures in bar.", "1", "K_p"),
            Output("log_constant", "Natural logarithm of the equilibrium constant.", "1", "k_ln"),
            Output("reaction_heat", "Heat of reaction for the coefficients as given.", "kJ/mol", "Δ H"),
            Output("reaction_entropy", "Entropy of reaction at 1 bar.", "J/(mol*K)", "Δ S"),
            Output("reaction_gibbs_energy", "Gibbs energy of reaction at 1 bar.", "kJ/mol", "Δ G_r"),
            Output("mole_change", "Change of the moles of gas.", "1", "Δ ν"),
            Output("unity_temperature", "Temperature at which the equilibrium constant is 1.", "degC", "t_K"),
        ),
        formulas=(
            "ΔH = Σν_i·H_i(T), ΔS = Σν_i·S_i(T)",
            "ΔG_r = ΔH − T·ΔS, k_ln = −ΔG_r/(R·T)",
            "K_p = exp(k_ln) = Π(p_i/1 bar)^ν_i",
        ),
        assumptions=("Ideal gases: heat capacity, enthalpy and entropy of each gas do not depend on the pressure.",),
        limitations=(
            (
                "At high pressure real gases deviate; near the dew point or above about 10 bar with polar gases check "
                "with an equation of state."
            ),
            "Only the gases of the list are known, between 200 K and 6000 K.",
            "The constant belongs to the equation as written: doubled coefficients square it.",
            "A large constant says nothing about the rate.",
        ),
        sources=(NASA,),
        related=(
            "mechanical/U-1202",
            "mechanical/U-1203",
            "mechanical/U-1207",
            "mechanical/U-2004",
        ),
        formula=_formula,
    )
)
