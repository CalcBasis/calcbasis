"""mechanical/R-4203 — Column with shear in two directions (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STIRRUP_STEEL,
    crushing,
    gb50010,
    stirrup_strength,
)

CALC_ID = "mechanical/R-4203"


def _formula(v, ctx):
    b, h, h0, b0 = v["width"], v["height"], v["effective_depth"], v["effective_width"]
    if h0 >= h or b0 >= b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the effective sizes must be below the sizes of the section.",
            hint="Take off the cover, the tie and half a bar.",
        )
    along, across = v["shear_x"] * 1000.0, v["shear_y"] * 1000.0
    force = math.hypot(along, across)
    if force <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give shear_x, shear_y or both.",
            hint="Without shear there is nothing to check.",
        )
    fc, ft, _ = CONCRETE[v["concrete"]]
    fyv = stirrup_strength(v["stirrup_steel"])
    help_ = 0.07 * min(v["force"] * 1000.0, 0.3 * fc * b * h)
    one = math.pi * v["tie_diameter"] ** 2 / 4.0 / v["spacing"] * fyv

    def side(clear, wide, deep, legs):
        slope = min(max(clear * 1000.0 / (2.0 * deep), 1.0), 3.0)
        plain = 1.75 / (slope + 1.0) * ft * wide * deep + help_
        return plain, plain + legs * one * deep

    plain_x, strong_x = side(v["clear_height"], b, h0, v["legs_x"])
    plain_y, strong_y = side(v["clear_height"], h, b0, v["legs_y"])
    cos, sin = along / force, across / force
    angle = math.degrees(math.atan2(across, along))
    # both parts of the shear force must stay below their limits
    limit = 0.25 * crushing(v["concrete"]) * fc * min(b * h0, h * b0)
    if angle <= 10.0:
        limit, strength = 0.25 * crushing(v["concrete"]) * fc * b * h0 / cos, strong_x / cos
        ctx.warn(
            "one_direction", "The force is within 10° of the x axis. Only this direction is checked, as 6.3.19 allows."
        )
    elif angle >= 80.0:
        limit, strength = 0.25 * crushing(v["concrete"]) * fc * h * b0 / sin, strong_y / sin
        ctx.warn(
            "one_direction", "The force is within 10° of the y axis. Only this direction is checked, as 6.3.19 allows."
        )
    else:
        strength = 1.0 / math.hypot(cos / strong_x, sin / strong_y)
    most = min(strength, limit)
    if force > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small", "The section crushes before the ties yield. Make it larger or use stronger concrete."
        )
    elif force > strength * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear force is above the strength. Use more ties.")
    elif along <= plain_x * cos and across <= plain_y * sin:
        ctx.warn(
            "no_ties_by_strength", "The concrete alone is strong enough (6.3.18). The ties follow the rules of R-4005."
        )
    return {
        "shear_strength": most / 1000.0,
        "utilization": 100.0 * force / most,
        "total_shear": force / 1000.0,
        "angle": angle,
        "strength_x": strong_x / 1000.0,
        "strength_y": strong_y / 1000.0,
        "section_limit": limit / 1000.0,
        "plain_x": plain_x / 1000.0,
        "plain_y": plain_y / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Column with shear in two directions (GB/T 50010)",
        version="1.0.0",
        summary="Shear strength of a rectangular concrete column whose shear force acts at an angle to its sides, to GB/T 50010, 6.3.16 to 6.3.19.",
        keywords=(
            "biaxial shear",
            "two-way shear",
            "column",
            "inclined shear force",
            "ties",
            "GB 50010",
            "双向受剪",
            "斜向剪力",
            "框架柱",
            "受剪承载力",
            "椭圆规律",
        ),
        inputs=(
            not_negative("shear_x", "Design shear force along the side h.", "kN", "V_x"),
            not_negative("shear_y", "Design shear force along the side b.", "kN", "V_y"),
            not_negative("force", "Design axial compression.", "kN", "N"),
            positive("width", "Side b of the section.", "mm", "b"),
            positive("height", "Side h of the section, along x.", "mm", "h"),
            positive("effective_depth", "Effective depth along x.", "mm", "h_0"),
            positive("effective_width", "Effective depth along y.", "mm", "b_0"),
            positive("clear_height", "Clear height of the column.", "m", "H_n"),
            CONCRETE_GRADE,
            STIRRUP_STEEL,
            positive("tie_diameter", "Diameter of the ties.", "mm", "d_v"),
            Param(
                "legs_x",
                "Tie legs along x.",
                whole=True,
                unit="1",
                symbol="n_x",
                hard_min=1,
                default=2,
                default_reason="one closed tie",
            ),
            Param(
                "legs_y",
                "Tie legs along y.",
                whole=True,
                unit="1",
                symbol="n_y",
                hard_min=1,
                default=2,
                default_reason="one closed tie",
            ),
            positive("spacing", "Spacing of the ties.", "mm", "s"),
        ),
        outputs=(
            Output("shear_strength", "Shear strength in the direction of the force.", "kN", "V_u"),
            Output("utilization", "Shear force over the strength.", "percent", "η"),
            Output("total_shear", "Shear force of both directions together.", "kN", "V"),
            Output("angle", "Angle between the force and the x axis.", "deg", "θ"),
            Output("strength_x", "Strength along x alone.", "kN", "V_ux"),
            Output("strength_y", "Strength along y alone.", "kN", "V_uy"),
            Output("section_limit", "Largest shear force for the section.", "kN", "V_max"),
            Output("plain_x", "Strength along x without ties.", "kN", "V_cx"),
            Output("plain_y", "Strength along y without ties.", "kN", "V_cy"),
        ),
        formulas=(
            "V = √(V_x² + V_y²), θ = arctan(V_y/V_x)",
            "V_cx = 1.75/(λ_x + 1)·f_t·b·h_0 + 0.07·N, V_ux = V_cx + f_yv·n_x·(π·d_v²/4)/s·h_0",
            "V_cy = 1.75/(λ_y + 1)·f_t·h·b_0 + 0.07·N, V_uy = V_cy + f_yv·n_y·(π·d_v²/4)/s·b_0",
            "λ_x = H_n/(2·h_0), λ_y = H_n/(2·b_0), from 1 to 3, N ≤ 0.3·f_c·b·h",
            "V_u = 1/√((cos(θ)/V_ux)² + (sin(θ)/V_uy)²) ≤ V_max",
            "V_max = 0.25·β_c·f_c·min(b·h_0, h·b_0)",
            "η = V/V_u",
        ),
        assumptions=(
            "The two strengths form an ellipse, as tests show.",
            "The moment changes its sign within the storey, so the clear height gives the shear span.",
        ),
        limitations=(
            SCOPE,
            "For frame columns in compression without an earthquake.",
            "Legs of an inner tie count in its shorter direction only if the tie is as long as the commentary to 6.3.17 asks.",
        ),
        sources=(
            gb50010("6.3.16 to 6.3.19", "Shear in two directions."),
            gb50010("6.3.12", "Shear span ratio of frame columns."),
        ),
        related=(
            "mechanical/R-4201",
            "mechanical/R-4303",
            "mechanical/R-4005",
        ),
        formula=_formula,
    )
)
