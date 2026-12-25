"""mechanical/K-2010 — combined stress at points of a crane girder."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-2010"


def _formula(v, ctx):
    def equal(p):
        a, b, t = p["length_stress"], p["cross_stress"], p["shear_stress"]
        return math.sqrt(a * a + b * b - a * b + 3.0 * t * t)

    values = [equal(p) for p in v["points"]]
    top = max(values)
    place = values.index(top)
    point = v["points"][place]
    a, b, t = point["length_stress"], point["cross_stress"], point["shear_stress"]
    middle, radius = 0.5 * (a + b), math.hypot(0.5 * (a - b), t)
    allowed = v["yield_strength"] / v["safety"]
    limit = v["combined_factor"] * allowed
    normal = max(max(abs(p["length_stress"]), abs(p["cross_stress"])) for p in v["points"])
    shear = max(abs(p["shear_stress"]) for p in v["points"])
    use = max(top / limit, normal / allowed, shear * math.sqrt(3.0) / allowed)
    if use > 1.0:
        ctx.warn("stress_too_high", "The stress is above the allowable value.")
    result = {
        "governing_point": place + 1,
        "equivalent_stress": top,
        "first_principal": middle + radius,
        "second_principal": middle - radius,
        "largest_shear": max(radius, abs(middle + radius) / 2.0, abs(middle - radius) / 2.0),
        "allowable_stress": allowed,
        "utilization": 100.0 * use,
    }
    if top > 0.0:
        result["yield_safety"] = v["yield_strength"] / top
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Combined stress in a crane girder",
        version="1.0.0",
        summary="Equivalent stress from bending, local wheel pressure and shear at several points of a section, with the principal stresses at the worst point and the use of the allowable stress.",
        keywords=(
            "von mises stress crane girder",
            "combined stress wheel pressure shear",
            "equivalent stress crane web",
            "起重机 复合应力 校核",
            "主梁 腹板 局部压应力 折算应力",
            "正应力 剪应力 合成",
        ),
        inputs=(
            Param(
                "points",
                "Points of the section. Take stresses that occur at the same time and place.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param(
                        "length_stress",
                        "Stress along the girder, from bending and axial force. Tension is positive.",
                        unit="MPa",
                        symbol="σ_x",
                    ),
                    Param(
                        "cross_stress",
                        "Stress across it, such as from a wheel. Compression is negative.",
                        unit="MPa",
                        symbol="σ_y",
                        default=0.0,
                        default_reason="no wheel above this point",
                    ),
                    Param(
                        "shear_stress",
                        "Shear stress from shear force and torsion.",
                        unit="MPa",
                        symbol="τ",
                        default=0.0,
                        default_reason="no shear",
                    ),
                ),
            ),
            positive("yield_strength", "Yield strength of the steel.", "MPa", "R_e"),
            Param("safety", "Safety factor against yield, from your code.", symbol="ν", hard_min=1.0, hard_max=5.0),
            Param(
                "combined_factor",
                "Factor by which your code lets the equivalent stress pass the allowable stress.",
                symbol="k",
                default=1.0,
                default_reason="no increase",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("governing_point", "Number of the row with the largest equivalent stress.", "1", "i"),
            Output("equivalent_stress", "Largest equivalent stress.", "MPa", "σ_v"),
            Output("first_principal", "Larger principal stress there.", "MPa", "σ_1"),
            Output("second_principal", "Smaller principal stress there.", "MPa", "σ_2"),
            Output("largest_shear", "Largest shear stress there in any direction.", "MPa", "τ_max"),
            Output("allowable_stress", "Allowable normal stress.", "MPa", "σ_a"),
            Output("yield_safety", "Yield strength over equivalent stress.", "1", "ν_v"),
            Output("utilization", "Largest use of all three checks.", "percent", "U"),
        ),
        formulas=(
            "σ_v = √(σ_x² + σ_y² − σ_x·σ_y + 3·τ²)",
            "σ_1,2 = (σ_x + σ_y)/2 ± √((σ_x − σ_y)²/4 + τ²)",
            "τ_max = max(|σ_1 − σ_2|, |σ_1|, |σ_2|)/2",
            "σ_a = R_e/ν, ν_v = R_e/σ_v",
            "U = max(σ_v/(k·σ_a), |σ_x|/σ_a, |σ_y|/σ_a, √3·|τ|/σ_a)",
        ),
        assumptions=(
            "The state of stress is plane, and the steel yields by the rule of von Mises.",
            "The shear limit is the allowable stress over √3.",
        ),
        limitations=(
            "The signs of the two normal stresses matter. Bending tension with wheel pressure across it is the bad case.",
            "Codes may have their own limits for wheel pressure and for welds.",
            "Plate buckling and fatigue need their own checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-3007", "mechanical/K-3101", "mechanical/K-2002", "mechanical/K-2401"),
        formula=_formula,
    )
)
