"""mechanical/Y-6206 — wire and bar drawing: stress, force and power."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BASRA_WIRE, cot, mean_flow_stress, scope_error

CALC_ID = "mechanical/Y-6206"


def _formula(v, ctx):
    entry, leave = v["entry_diameter"], v["exit_diameter"]
    if leave >= entry:
        raise scope_error(CALC_ID, "the wire does not get thinner.", "Give the diameter before and after the die.")
    alpha = math.radians(v["die_angle"])
    strain = 2.0 * math.log(entry / leave)
    stress = mean_flow_stress(v["strength_coefficient"], v["hardening_exponent"], strain)
    contact = (entry - leave) / (2.0 * math.sin(alpha))
    # below 1 the empirical factor has no meaning: redundant work cannot be negative
    factor = max(0.88 + 0.12 * 0.5 * (entry + leave) / contact, 1.0)
    draw = stress * (1.0 + v["friction"] * cot(alpha)) * factor * strain + v["back_stress"]
    area = math.pi / 4.0 * leave**2
    final = v["strength_coefficient"] * strain ** v["hardening_exponent"]
    use = draw / final
    if use > 1.0:
        ctx.warn("wire_breaks", "The draw stress is above the strength of the drawn wire: it stretches or breaks.")
    elif use > 0.6:
        ctx.warn("little_reserve", "More than 60 % of the strength of the drawn wire is used: expect breaks.")
    out = {
        "reduction": 100.0 * (1.0 - (leave / entry) ** 2),
        "strain": strain,
        "mean_flow_stress": stress,
        "redundancy": factor,
        "draw_stress": draw,
        "force": draw * area / 1000.0,
        "exit_flow_stress": final,
        "stress_use": use,
    }
    if v["exit_speed"] is not None:
        out["power"] = out["force"] * v["exit_speed"]
    if v["heat_capacity"] is not None:
        out["temperature_rise"] = (draw - v["back_stress"]) / v["heat_capacity"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wire and bar drawing: stress, force and power",
        version="1.0.0",
        summary="Draw stress of one die with friction and redundant work, the force and power, the share of the strength of the drawn wire that is used and the rise in temperature.",
        keywords=(
            "wire drawing",
            "bar drawing",
            "draw stress",
            "drawing force",
            "拉丝",
            "拉拔",
            "拉拔力",
            "拉拔应力",
        ),
        inputs=(
            Param(
                "entry_diameter",
                "Diameter before the die.",
                unit="mm",
                symbol="D_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "exit_diameter",
                "Diameter after the die.",
                unit="mm",
                symbol="D_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("die_angle", "Half angle of the die.", unit="deg", symbol="α", hard_max=45.0, hard_min=1.0),
            Param("friction", "Friction in the die.", symbol="μ", hard_min=0.0, hard_max=1.0),
            Param(
                "strength_coefficient",
                "Strength coefficient of the flow curve K·εⁿ; with n = 0 simply the flow stress.",
                unit="MPa",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hardening_exponent",
                "Hardening exponent of the flow curve K·εⁿ.",
                symbol="n",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "back_stress",
                "Stress in the wire before the die.",
                unit="MPa",
                symbol="σ_b",
                required=False,
                default=0.0,
                default_reason="no back pull",
                hard_min=0.0,
            ),
            Param(
                "exit_speed",
                "Speed of the drawn wire.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_capacity",
                "Density times specific heat of the metal, for the rise in temperature.",
                unit="MJ/(m**3*K)",
                symbol="ρc",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("reduction", "Reduction of the section.", "percent", "r"),
            Output("strain", "True strain.", "1", "ε"),
            Output("mean_flow_stress", "Mean flow stress in the die.", "MPa", "σ_m"),
            Output("redundancy", "Factor for redundant work.", "1", "φ"),
            Output("draw_stress", "Draw stress.", "MPa", "σ_d"),
            Output("force", "Draw force.", "kN", "F"),
            Output("exit_flow_stress", "Flow stress of the drawn wire.", "MPa", "σ_1"),
            Output("stress_use", "Draw stress over the flow stress of the drawn wire.", "1", "u"),
            Output("power", "Draw power.", "kW", "P"),
            Output("temperature_rise", "Rise of the mean temperature if no heat is lost.", "delta_degC", "ΔT"),
        ),
        formulas=(
            "σ_d = σ_m·(1 + μ/tan α)·φ·ln(A_0/A_1) + σ_b",
            "φ = 0.88 + 0.12·D_m/L_c, D_m = (D_0 + D_1)/2, L_c = (D_0 − D_1)/(2·sin α)",
            "σ_m = K·εⁿ/(1 + n), σ_1 = K·εⁿ",
            "F = σ_d·A_1, P = F·v, ΔT = (σ_d − σ_b)/ρc",
        ),
        assumptions=(
            "Round wire, conical die, soft wire before the die.",
            "The back stress adds to the draw stress in full, which is slightly on the safe side.",
        ),
        limitations=(
            "For wire that has been drawn before, enter the mean flow stress as K with n = 0.",
            "The skin gets much hotter than the mean, because friction acts there.",
        ),
        sources=(BASRA_WIRE,),
        related=(
            "mechanical/Y-6207",
            "mechanical/Y-6201",
            "mechanical/Y-5404",
        ),
        formula=_formula,
    )
)
