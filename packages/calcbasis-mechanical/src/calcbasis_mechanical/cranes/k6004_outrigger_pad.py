"""mechanical/K-6004 — size and bending of an outrigger pad."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6004"


def _formula(v, ctx):
    load, soil = v["foot_load"], v["ground_pressure"]
    thickness = v["thickness"]
    own = v["density"] * GRAVITY * thickness / 1000.0 / 1000.0 if thickness is not None else 0.0  # kPa
    if own >= soil:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the pad alone overloads the ground.", hint="Check thickness and units."
        )
    needed = load / (soil - own)
    side = v["pad_side"] if v["pad_side"] is not None else math.sqrt(needed)
    foot = v["foot_size"] / 1000.0
    if foot > side:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the foot is larger than the pad.",
            hint="The ground may carry the foot without a pad. Check foot_size and units.",
        )
    pressure = load / side**2 + own
    result = {
        "needed_area": needed,
        "needed_side": math.sqrt(needed),
        "used_side": side,
        "pressure": pressure,
        "ground_utilization": 100.0 * pressure / soil,
    }
    if pressure > soil * (1.0 + 1e-9):
        ctx.warn("ground_overloaded", "The pressure under the pad is above the allowable ground pressure.")
    overhang = (side - foot) / 2.0
    moment = load / side**2 * side * overhang**2 / 2.0
    result["overhang"] = overhang
    result["moment"] = moment
    if v["allowable_stress"] is not None:
        needs = math.sqrt(6.0 * moment / (side * v["allowable_stress"] * 1000.0)) * 1000.0
        result["least_thickness"] = needs
    if thickness is not None:
        stress = 6.0 * moment / (side * (thickness / 1000.0) ** 2) / 1000.0
        result["bending_stress"] = stress
        result["pad_mass"] = v["density"] * side**2 * thickness / 1000.0
        if v["allowable_stress"] is not None:
            result["stress_utilization"] = 100.0 * stress / v["allowable_stress"]
            if stress > v["allowable_stress"] * (1.0 + 1e-9):
                ctx.warn("pad_too_thin", "The bending stress in the pad is above its allowable stress.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Outrigger pad size and thickness",
        version="1.0.0",
        summary="Side length of a square crane pad for the allowable ground pressure, the pressure under a given pad, and its bending stress and thickness.",
        keywords=(
            "outrigger pad size",
            "crane mat ground pressure",
            "outrigger pad thickness",
            "ground bearing pressure crane",
            "steel plate under outrigger",
            "支腿垫板",
            "支腿垫板面积",
            "地基承压 起重机",
        ),
        inputs=(
            positive("foot_load", "Largest load of the outrigger foot.", "kN", "R"),
            positive("ground_pressure", "Allowable pressure on the ground.", "kPa", "q_all"),
            positive("foot_size", "Side of the square foot. For a round foot use 0.89 of its diameter.", "mm", "a"),
            positive("pad_side", "Side of the square pad. Empty: the smallest one.", "m", "B", required=False),
            positive("thickness", "Thickness of the pad.", "mm", "t", required=False),
            positive("allowable_stress", "Allowable bending stress of the pad.", "MPa", "σ_all", required=False),
            optional_zero("density", "Density of the pad, to count its own mass.", "kg/m**3", "ρ", "own mass left out"),
        ),
        outputs=(
            Output("needed_area", "Smallest pad area.", "m**2", "A_req"),
            Output("needed_side", "Side of the smallest square pad.", "m", "B_req"),
            Output("used_side", "Side of the pad for the results below.", "m", "B_u"),
            Output("pressure", "Pressure on the ground.", "kPa", "q"),
            Output("ground_utilization", "Pressure over allowable pressure.", "percent", "η_q"),
            Output("overhang", "Part of the pad beyond the foot.", "m", "e"),
            Output("moment", "Bending moment at the edge of the foot.", "kN*m", "M"),
            Output("bending_stress", "Bending stress in the pad.", "MPa", "σ"),
            Output("least_thickness", "Smallest thickness for the allowable stress.", "mm", "t_min"),
            Output("stress_utilization", "Bending stress over allowable stress.", "percent", "η_σ"),
            Output("pad_mass", "Mass of the pad.", "kg", "m_p"),
        ),
        formulas=(
            "A_req = R/(q_all − ρ·g·t), B_req = √A_req",
            "q = R/B_u² + ρ·g·t, η_q = q/q_all",
            "e = (B_u − a)/2, M = R/B_u·e²/2",
            "σ = 6·M/(B_u·t²), t_min = √(6·M/(B_u·σ_all))",
            "η_σ = σ/σ_all, m_p = ρ·B_u²·t",
        ),
        assumptions=(
            "The pressure under the pad is even. The foot stands in the middle and is stiff.",
            "The whole width of the pad bends at the edge of the foot.",
        ),
        limitations=(
            "A thin or soft pad bends and presses hardest under the foot, so the ground feels more than this mean pressure. Keep the overhang short: less than about twice the thickness is a common rule for timber.",
            "The allowable ground pressure must come from the site. Trenches, cellars, slopes and pipes near the foot need an engineer.",
            "Timber must also carry the foot across the grain and the shear at its edge.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6001",),
        formula=_formula,
    )
)
