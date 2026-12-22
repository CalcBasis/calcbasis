"""mechanical/T-6005 — hoop stress of a tank shell in an earthquake."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import DIAMETER, GRAVITY_INPUT, JOINT, OTHER_EDITIONS, api650, positive
from ._seismic import CONVECTIVE, IMPULSIVE, LEVEL, VERTICAL

CALC_ID = "mechanical/T-6005"


def _formula(v, ctx):
    d, h, y, g = v["diameter"], v["liquid_level"], v["depth"], v["specific_gravity"]
    if y > h * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the depth is larger than the liquid level.",
            hint="depth counts downward from the liquid surface to the lower edge of the course.",
        )
    static = 4.9 * d * max(y - 0.3, 0.0) * g
    if d / h >= 4.0 / 3.0:
        x = y / h
        impulsive = 8.48 * v["impulsive_acceleration"] * g * d * h * (x - 0.5 * x**2) * math.tanh(0.866 * d / h)
    elif y < 0.75 * d:
        x = y / (0.75 * d)
        impulsive = 5.22 * v["impulsive_acceleration"] * g * d**2 * (x - 0.5 * x**2)
    else:
        impulsive = 2.6 * v["impulsive_acceleration"] * g * d**2
    a, b = 3.68 * (h - y) / d, 3.68 * h / d
    fade = math.exp(a - b) * (1.0 + math.exp(-2.0 * a)) / (1.0 + math.exp(-2.0 * b))
    convective = 1.85 * v["convective_acceleration"] * g * d**2 * fade
    dynamic = math.sqrt(impulsive**2 + convective**2 + (v["vertical_acceleration"] * static) ** 2)
    allowable = v["joint_efficiency"] * min(1.33 * v["design_stress"], 0.9 * v["yield_strength"])
    stress = (static + dynamic) / v["thickness"]
    if stress > allowable * (1.0 + 1e-9):
        ctx.warn("overstressed", f"The hoop stress of {stress:.4g} MPa is above the allowable {allowable:.4g} MPa.")
    return {
        "hoop_stress": stress,
        "allowable_stress": allowable,
        "utilization": 100.0 * stress / allowable,
        "static_force": static,
        "impulsive_force": impulsive,
        "convective_force": convective,
        "dynamic_force": dynamic,
        "required_thickness": (static + dynamic) / allowable,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic hoop stress of a tank shell",
        version="1.0.0",
        summary=(
            "Hoop stress in a course of a storage tank from the liquid at rest and from the impulsive, sloshing and vertical motion in "
            "an earthquake, against the allowable stress of API 650."
        ),
        keywords=(
            "hydrodynamic hoop stress",
            "seismic hoop stress",
            "dynamic liquid hoop force",
            "tank shell earthquake stress",
            "动液压环向应力",
            "地震环向应力",
            "罐壁动水压力",
            "竖向地震 罐壁",
        ),
        inputs=(
            DIAMETER,
            LEVEL,
            positive("depth", "Depth of the lower edge of the course below the liquid surface.", "m", "Y"),
            positive("thickness", "Corroded thickness of the course.", "mm", "t"),
            GRAVITY_INPUT,
            IMPULSIVE,
            CONVECTIVE,
            VERTICAL,
            positive("design_stress", "Allowable stress for the product, from mechanical/T-1101.", "MPa", "S_d"),
            positive("yield_strength", "Smaller yield strength of plate and weld metal.", "MPa", "F_y"),
            JOINT,
        ),
        outputs=(
            Output("hoop_stress", "Largest hoop stress.", "MPa", "σ_T"),
            Output("allowable_stress", "Allowable hoop stress with an earthquake.", "MPa", "σ_all"),
            Output("utilization", "Hoop stress over allowable stress.", "percent", "η"),
            Output("static_force", "Hoop force of the liquid at rest.", "N/mm", "N_h"),
            Output("impulsive_force", "Impulsive hoop force.", "N/mm", "N_i"),
            Output("convective_force", "Convective hoop force.", "N/mm", "N_c"),
            Output("dynamic_force", "Dynamic hoop force, all parts.", "N/mm", "N_s"),
            Output("required_thickness", "Smallest corroded thickness.", "mm", "t_req"),
        ),
        formulas=(
            "N_h = 4.9·D·(Y − 0.3)·G, lengths in m, N in N/mm",
            "D/H ≥ 4/3: N_i = 8.48·A_i·G·D·H·(Y/H − 0.5·(Y/H)²)·tanh(0.866·D/H)",
            "D/H < 4/3: N_i = 5.22·A_i·G·D²·(x − 0.5·x²), x = Y/(0.75·D); N_i = 2.6·A_i·G·D² for x ≥ 1",
            "N_c = 1.85·A_c·G·D²·cosh(3.68·(H − Y)/D)/cosh(3.68·H/D)",
            "N_s = √(N_i² + N_c² + (A_v·N_h)²), σ_T = (N_h + N_s)/t",
            "σ_all = E·min(1.33·S_d, 0.9·F_y), η = σ_T/σ_all, t_req = (N_h + N_s)/σ_all",
        ),
        assumptions=(
            "The liquid at rest is taken 0.3 m above the lower edge of the course, as in the 1-foot method.",
            "The parts do not peak together, so their squares are added.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Hydrostatic design with corrosion allowance and the water test need their own check, see mechanical/T-2001.",
        ),
        sources=(
            api650(
                "Appendix E, E.6.1.4 and E.6.2.4",
                "Dynamic hoop forces in SI units and the allowable stress; Annex EC, example 6.",
            ),
        ),
        related=("mechanical/T-2001", "mechanical/T-6001", "mechanical/T-6007"),
        formula=_formula,
    )
)
