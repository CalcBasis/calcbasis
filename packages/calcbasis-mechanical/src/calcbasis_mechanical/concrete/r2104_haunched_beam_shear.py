"""mechanical/R-2104 — Shear of a beam with a sloping tension side (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    LOAD_KIND,
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    crushing,
    gb50010,
    shear_share,
    stirrup_strength,
    web_factor,
)

CALC_ID = "mechanical/R-2104"


def _formula(v, ctx):
    b, h0, d = v["width"], v["effective_depth"], v["stirrup_diameter"]
    fc, ft, _ = CONCRETE[v["concrete"]]
    fy, fyv = STEEL[v["steel"]][1], stirrup_strength(v["stirrup_steel"])
    share, _ = shear_share(v["load_kind"], v["shear_span"], h0, CALC_ID)
    angle = math.radians(v["slope"])
    pull = fyv * v["legs"] * math.pi * d**2 / 4.0 / v["spacing"]
    plain = share * ft * b * h0
    ties = pull * h0
    arm, reach = 0.9 * h0, h0
    # the stirrups across the crack stand on average half its length away from the compressed zone
    turned = v["moment"] * 1e6 - 0.8 * pull * reach * reach / 2.0
    lift = turned / (arm + reach * math.tan(angle)) * math.tan(angle)
    most = fy * v["steel_area"] * math.sin(angle)
    if lift > most:
        ctx.warn("bars_yield", "The sloping bars yield before they give this force. Their strength counts.")
    lift = max(min(lift, most), 0.0)
    limit = web_factor(h0 / b) * crushing(v["concrete"]) * fc * b * h0
    total = min(plain + ties + lift, limit)
    shear = v["shear"] * 1000.0
    if shear > limit * (1.0 + 1e-9):
        ctx.warn("section_too_small", "The shear force is above the limit of the section (6.3.1).")
    elif shear > total * (1.0 + 1e-9):
        ctx.warn("too_few_stirrups", "The shear force is above the strength. Put the stirrups closer.")
    needed = max(shear - plain - lift, 0.0) / h0
    result = {
        "utilization": 100.0 * shear / total,
        "capacity": total / 1000.0,
        "concrete_share": plain / 1000.0,
        "stirrup_share": ties / 1000.0,
        "slope_share": lift / 1000.0,
        "level_capacity": min(plain + ties, limit) / 1000.0,
        "section_limit": limit / 1000.0,
        "stirrup_ratio": 100.0 * pull / fyv / b,
        "least_stirrup_ratio": 24.0 * ft / fyv,
    }
    if needed > 0.0:
        result["needed_steel"] = 1000.0 * needed / fyv
    if shear > 0.7 * ft * b * h0 and result["stirrup_ratio"] < result["least_stirrup_ratio"] * (1.0 - 1e-9):
        ctx.warn("least_stirrups", "The stirrups are below the least amount (9.2.9).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear of a beam with a sloping tension side (GB/T 50010)",
        version="1.0.0",
        summary="Shear strength with stirrups of a beam or bracket slab whose tension side slopes, with the vertical part of the sloping bars, to GB/T 50010, 6.3.8.",
        keywords=(
            "haunched beam",
            "tapered beam",
            "variable depth beam",
            "shear strength",
            "sloping tension bars",
            "cantilever",
            "变截面梁",
            "受拉边倾斜",
            "变高度梁",
            "斜截面受剪",
            "加腋梁",
            "悬臂梁受剪",
        ),
        inputs=(
            positive(
                "shear", "Design shear force at the section where the crack starts at the tension side.", "kN", "V"
            ),
            not_negative(
                "moment", "Design moment at the section where this crack ends at the compressed side.", "kN*m", "M"
            ),
            positive("width", "Width of the web.", "mm", "b"),
            positive("effective_depth", "Effective depth of the section where the crack starts.", "mm", "h_0"),
            Param(
                "slope",
                "Angle between the sloping tension bars and the axis of the beam. The beam must get deeper where the moment gets larger.",
                unit="deg",
                symbol="β",
                default=0.0,
                default_reason="a level tension side",
                hard_min=0.0,
                hard_max=45.0,
            ),
            CONCRETE_GRADE,
            BARS,
            positive("steel_area", "Sloping bars at the tension side.", "mm**2", "A_s"),
            STIRRUP_STEEL,
            positive("stirrup_diameter", "Diameter of the stirrups.", "mm", "d_v"),
            Param(
                "legs",
                "Number of legs across the width.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="one closed stirrup",
                hard_min=1.0,
                hard_max=12.0,
            ),
            positive("spacing", "Spacing of the stirrups.", "mm", "s"),
            *LOAD_KIND,
        ),
        outputs=(
            Output("utilization", "Shear force over the shear strength.", "percent", "η"),
            Output("capacity", "Shear strength, not above the limit of the section.", "kN", "V_u"),
            Output("concrete_share", "Part of the concrete.", "kN", "V_c"),
            Output("stirrup_share", "Part of the stirrups.", "kN", "V_s"),
            Output("slope_share", "Vertical part of the force in the sloping bars.", "kN", "V_sp"),
            Output(
                "level_capacity",
                "Strength without the slope, for the place where the beam changes its depth.",
                "kN",
                "V_cs",
            ),
            Output("section_limit", "Largest shear force of the section.", "kN", "V_max"),
            Output("needed_steel", "Stirrups needed for each metre, all legs.", "mm**2/m", "a_sv"),
            Output("stirrup_ratio", "Amount of the stirrups.", "percent", "ρ_sv"),
            Output("least_stirrup_ratio", "Least amount where V > 0.7·f_t·b·h_0.", "percent", "ρ_min"),
        ),
        formulas=(
            "V ≤ V_u = V_c + V_s + V_sp ≤ V_max",
            "V_c = α_cv·f_t·b·h_0, α_cv = 0.7, or 1.75/(λ + 1) for point loads",
            "V_s = f_yv·A_sv/s·h_0, A_sv = n·π·d_v²/4",
            "V_sp = (M − 0.8·V_s·c/2)/(z + c·tanβ)·tanβ ≤ f_y·A_s·sinβ",
            "z = 0.9·h_0, c = h_0",
            "V_max = 0.25·β_c·f_c·b·h_0 up to h_0/b = 4, 0.20 from 6 on",
        ),
        assumptions=("The stirrups across the crack are spread evenly, so they act c/2 away from its end.",),
        limitations=(
            SCOPE,
            "Without bent-up bars and without prestress.",
            "Check the place where the depth changes also as a beam of constant depth: there compare V with level_capacity.",
            "If the beam gets deeper where the moment gets smaller, the slope takes strength away. Do not use this calculation then.",
        ),
        sources=(
            gb50010("6.3.8", "Shear of beams with a sloping tension side."),
            gb50010("6.3.1 and 6.3.4", "Limit of the section, concrete and stirrups."),
        ),
        related=(
            "mechanical/R-2101",
            "mechanical/R-2102",
            "mechanical/R-2108",
        ),
        formula=_formula,
    )
)
