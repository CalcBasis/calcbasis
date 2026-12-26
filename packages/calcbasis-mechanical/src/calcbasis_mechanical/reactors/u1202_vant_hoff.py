"""mechanical/U-1202 — equilibrium constant at another temperature."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GAS_CONSTANT, ZERO, one_of, own, positive, scope_error, temperature
from ._equilibrium import vant_hoff

CALC_ID = "mechanical/U-1202"


def _formula(v, ctx):
    t0, t1, dc = v["reference_temperature"] + ZERO, v["temperature"] + ZERO, v["capacity_change"]
    given = one_of(CALC_ID, v, ("reaction_enthalpy", "second_constant"))
    log0 = math.log(v["equilibrium_constant"])
    if given == "reaction_enthalpy":
        heat = 1000.0 * v["reaction_enthalpy"]
        log1 = vant_hoff(log0, t0, heat, dc, t1)
    else:
        if t1 == t0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the two temperatures are equal.", hint="Give two temperatures."
            )
        log1 = math.log(v["second_constant"])
        heat = (log1 - vant_hoff(log0, t0, 0.0, dc, t1)) * GAS_CONSTANT / (1.0 / t0 - 1.0 / t1)
    if abs(log1) > 690.0 or abs(log1 - log0) > 690.0:
        raise scope_error(CALC_ID, "the equilibrium constant leaves the range of numbers.", "Check the data.")
    return {
        "constant_result": math.exp(log1),
        "ratio": math.exp(log1 - log0),
        "reaction_heat": heat / 1000.0,
        "reaction_heat_other": (heat + dc * (t1 - t0)) / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Equilibrium constant at another temperature (van 't Hoff equation)",
        version="1.0.0",
        summary=(
            "Carries an equilibrium constant to another temperature with the heat of reaction and, if known, the "
            "change of the heat capacity; or finds the heat of reaction from two equilibrium constants."
        ),
        keywords=(
            "van 't Hoff equation",
            "equilibrium constant temperature",
            "Le Chatelier temperature",
            "heat of reaction from equilibrium constants",
            "范特霍夫公式",
            "平衡常数与温度",
            "平衡移动",
            "由平衡常数求反应热",
        ),
        inputs=(
            positive("equilibrium_constant", "Known equilibrium constant, as a number in any unit.", "1", "K_R"),
            temperature("reference_temperature", "Temperature of the known equilibrium constant.", "t_R"),
            temperature("temperature", "Other temperature.", "t"),
            Param(
                "reaction_enthalpy",
                "Heat of reaction at the reference temperature: negative if heat is released. Give this or the second constant.",
                unit="kJ/mol",
                symbol="Δ H",
                hard_min=-20000.0,
                hard_max=20000.0,
                required=False,
            ),
            Param(
                "capacity_change",
                "Change of the heat capacity by the reaction.",
                unit="J/(mol*K)",
                symbol="Δ C_p",
                required=False,
                default=0.0,
                default_reason="constant heat of reaction",
            ),
            positive(
                "second_constant",
                "Equilibrium constant at the other temperature, to find the heat of reaction.",
                "1",
                "K_2",
                required=False,
            ),
        ),
        outputs=(
            Output("constant_result", "Equilibrium constant at the other temperature.", "1", "K_T"),
            Output("ratio", "New over known equilibrium constant.", "1", "K_r"),
            Output("reaction_heat", "Heat of reaction at the reference temperature.", "kJ/mol", "Δ H_R"),
            Output("reaction_heat_other", "Heat of reaction at the other temperature.", "kJ/mol", "Δ H_T"),
        ),
        formulas=(
            "ln(K_T/K_R) = (ΔH − T_R·ΔC_p)/R·(1/T_R − 1/T) + ΔC_p/R·ln(T/T_R)",
            "ΔH_T = ΔH_R + ΔC_p·(T − T_R)",
        ),
        assumptions=("The change of the heat capacity does not depend on the temperature.",),
        limitations=(
            (
                "With constants in concentrations the heat of reaction in the equation is the internal energy; the "
                "difference is Δν·R·T."
            ),
            (
                "Over some hundred kelvin the change of the heat capacity matters. For gases of the NASA list use "
                "mechanical/U-1201."
            ),
        ),
        sources=(
            own(
                "Van 't Hoff equation",
                "d(ln K)/dT = ΔH/(R·T²), integrated with a heat of reaction that changes linearly with the temperature.",
            ),
        ),
        related=(
            "mechanical/U-1201",
            "mechanical/U-1103",
            "mechanical/U-1203",
            "mechanical/U-2001",
        ),
        formula=_formula,
    )
)
