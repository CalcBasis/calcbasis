"""mechanical/X-1307 — Poynting correction."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import R_GAS, ZERO, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-1307"


THEORY = own(
    "Change of the fugacity of a liquid with pressure",
    "Integral of V·dP/(R·T) from the vapour pressure to P with V = V_1·e^(−κ·(P − p_s)).",
)


def _formula(v, ctx):
    kelvin = v["temperature"] + ZERO
    if kelvin <= 0.0:
        raise value_error(CALC_ID, "the temperature must be above absolute zero.", "Check the temperature.")
    rise = (v["pressure"] - v["vapor_pressure"]) / 1000.0  # MPa
    yielding = v["compressibility"]
    if yielding * abs(rise) > 0.5:
        raise scope_error(CALC_ID, "the liquid would change its volume by more than half.", "Check κ and the pressure.")
    length = rise if yielding == 0.0 else -math.expm1(-yielding * rise) / yielding
    exponent = v["molar_volume"] * length / (R_GAS * kelvin)
    if exponent > 50.0:
        raise scope_error(
            CALC_ID, "the pressure is too high for this correction.", "Check the pressure and the volume."
        )
    factor = math.exp(exponent)
    fugacity = v["vapor_pressure"] * v["saturated_fugacity_coefficient"] * factor
    if rise < 0.0:
        ctx.warn("below_vapor_pressure", "The pressure is below the vapour pressure: the pure liquid would boil.")
    ratio = v["activity_coefficient"] * v["saturated_fugacity_coefficient"] * factor / v["vapor_fugacity_coefficient"]
    ideal = v["vapor_pressure"] / v["pressure"]
    return {
        "poynting_factor": factor,
        "liquid_fugacity": fugacity,
        "k_value": ratio * ideal,
        "ideal_k_value": ideal,
        "deviation": 100.0 * (ratio - 1.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Liquid fugacity at high pressure: Poynting correction of the equilibrium constant",
        version="1.0.0",
        summary=(
            "Fugacity of a liquid far above its vapour pressure, with the equilibrium constant that follows from "
            "it and the error of Raoult's law at this pressure."
        ),
        keywords=(
            "Poynting correction",
            "liquid fugacity high pressure",
            "K-value high pressure",
            "fugacity of compressed liquid",
            "Poynting factor",
            "Poynting 修正",
            "高压 液相逸度",
            "逸度 校正",
            "高压 平衡常数",
            "压力 对逸度的影响",
        ),
        inputs=(
            temperature("temperature", "Temperature.", "t"),
            positive("pressure", "Pressure of the liquid (absolute).", "kPa", "P"),
            positive("vapor_pressure", "Vapour pressure of the pure component at this temperature.", "kPa", "p_s"),
            positive("molar_volume", "Molar volume of the saturated liquid.", "cm**3/mol", "V_1"),
            Param(
                "compressibility",
                "Isothermal compressibility of the liquid.",
                unit="1/MPa",
                symbol="κ",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="liquid does not yield",
            ),
            positive(
                "saturated_fugacity_coefficient",
                "Fugacity coefficient of the pure vapour at its vapour pressure.",
                "1",
                "φ_s",
                default=1.0,
                default_reason="ideal gas at saturation",
                hard_max=10.0,
            ),
            positive(
                "vapor_fugacity_coefficient",
                "Fugacity coefficient of the component in the vapour at the pressure P.",
                "1",
                "φ_v",
                default=1.0,
                default_reason="ideal gas",
                hard_max=1000.0,
            ),
            positive(
                "activity_coefficient",
                "Activity coefficient in the liquid.",
                "1",
                "γ",
                default=1.0,
                default_reason="ideal liquid",
                hard_max=1e6,
            ),
        ),
        outputs=(
            Output("poynting_factor", "Factor by which the pressure raises the fugacity.", "1", "F_P"),
            Output("liquid_fugacity", "Fugacity of the pure liquid at the pressure P.", "kPa", "f_L"),
            Output("k_value", "Equilibrium constant y/x with all corrections.", "1", "K"),
            Output("ideal_k_value", "Equilibrium constant after Raoult.", "1", "K_R"),
            Output("deviation", "Deviation of the corrected value from Raoult.", "%", "δ_K"),
        ),
        formulas=(
            "F_P = exp{V_1·[1 − e^(−κ·(P − p_s))]/(κ·R·T)}; for κ = 0: F_P = exp[V_1·(P − p_s)/(R·T)]",
            "f_L = p_s·φ_s·F_P",
            "K = γ·f_L/(φ_v·P), K_R = p_s/P",
            "δ_K = 100·(K/K_R − 1)",
        ),
        assumptions=("The compressibility is constant between the vapour pressure and P.",),
        limitations=(
            (
                "Not close to the critical point of the component, where the liquid yields strongly. Take an equation "
                "of state there: mechanical/X-1301."
            ),
            (
                "The fugacity coefficients come from elsewhere, for instance from mechanical/X-1301. Without them the "
                "vapour counts as an ideal gas, which is rarely right at pressures where the Poynting factor matters."
            ),
        ),
        sources=(THEORY,),
        related=(
            "mechanical/X-1301",
            "mechanical/X-1001",
            "mechanical/X-1401",
        ),
        formula=_formula,
    )
)
