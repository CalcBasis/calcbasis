"""mechanical/J-2406 — wall under vertical load and wind together (Eurocode 6, Annex I)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996, scope_error

CALC_ID = "mechanical/J-2406"


def _formula(v, ctx):
    thickness, height, force = v["wall_thickness"], v["height"], v["vertical_force"]
    slenderness = 1000.0 * v["effective_height"] / (v["effective_thickness"] or thickness)
    share = min(8.0 * v["strength_ratio"] * v["bending_coefficient"] * (v["length"] / height) ** 2, 1.0)
    wind = share * v["wind_load"] * height**2 / 8.0
    offset = 1000.0 * ((v["vertical_moment"] + wind) / force + v["effective_height"] / 450.0)
    if slenderness > 15.0:
        offset += 0.002 * v["creep_coefficient"] * slenderness * math.sqrt(thickness * offset)
    offset = max(offset, 0.05 * thickness)
    if offset >= 0.5 * thickness:
        raise scope_error(
            CALC_ID,
            "the wind pushes the vertical load out of the wall.",
            "Check the wall in bending with mechanical/J-2404, or make it thicker.",
        )
    bend = max(slenderness / math.sqrt(v["modulus_ratio"]) - 0.063, 0.0) / (0.73 - 1.17 * offset / thickness)
    factor = (1.0 - 2.0 * offset / thickness) * math.exp(-(bend**2) / 2.0)
    capacity = factor * thickness * v["strength"]
    if slenderness > 27.0:
        ctx.warn("too_slender", "The slenderness ratio is above 27, the limit for walls under vertical load.")
    if force > capacity:
        ctx.warn("overloaded", "The vertical load is above what the wall carries.")
    return {
        "utilization": force / capacity,
        "capacity": capacity,
        "reduction": share,
        "wind_moment": wind,
        "eccentricity": offset,
        "factor": factor,
        "slenderness": slenderness,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wall under vertical load and wind together (Eurocode 6, Annex I)",
        version="1.0.0",
        summary="Vertical load that a wall held on three or four edges carries at mid height while wind bends it.",
        keywords=(
            "combined vertical and lateral loading",
            "wind and vertical load",
            "Annex I",
            "wall on four edges",
            "共同作用",
            "竖向与水平荷载",
            "风荷载偏心",
            "附录I",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "vertical_force",
                "Design load per metre at mid height.",
                unit="kN/m",
                symbol="N_md",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("wind_load", "Design wind load on the wall.", unit="kPa", symbol="W_Ed", hard_min=0.0),
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("height", "Clear height of the wall.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length",
                "Length of the wall between its side supports.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_coefficient",
                "Bending moment coefficient of the wall under wind (mechanical/J-2404).",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_ratio",
                "Orthogonal ratio of the flexural strengths (mechanical/J-2404).",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_height",
                "Effective height (mechanical/J-1308).",
                unit="m",
                symbol="h_ef",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_thickness",
                "Effective thickness. Without it the thickness of the wall.",
                unit="mm",
                symbol="t_ef",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_DESIGN_STRENGTH,
            Param(
                "vertical_moment",
                "Moment per metre at mid height from the vertical loads.",
                unit="kN",
                symbol="M_md",
                required=False,
                default=0.0,
                default_reason="load on the axis at mid height",
                hard_min=0.0,
            ),
            Param(
                "creep_coefficient",
                "Final creep coefficient of the masonry. It counts above a slenderness of 15.",
                symbol="φ",
                hard_min=0.0,
            ),
            Param(
                "modulus_ratio",
                "Elastic modulus over characteristic strength.",
                symbol="K_E",
                required=False,
                default=1000.0,
                default_reason="the value that EN 1996-1-1 recommends",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Load per metre that the wall carries at mid height.", "kN/m", "N_Rd"),
            Output("reduction", "Part of the wind that the wall carries from floor to floor.", "1", "k"),
            Output("wind_moment", "Moment per metre at mid height from that part.", "kN", "M_w"),
            Output("eccentricity", "Eccentricity at mid height with creep.", "mm", "e_mk"),
            Output("factor", "Reduction factor at mid height.", "1", "Φ_m"),
            Output("slenderness", "Slenderness ratio.", "1", "λ"),
        ),
        formulas=(
            "k = 8·μ·α·l²/h² ≤ 1",
            "M_w = k·W_Ed·h²/8",
            "e_m = (M_md + M_w)/N_md + h_ef/450",
            "e_mk = e_m + 0.002·φ·λ·√(t·e_m) ≥ 0.05·t, creep for λ > 15",
            "Φ_m = (1 − 2·e_mk/t)·exp(−u_λ²/2)",
            "u_λ = (λ/√K_E − 0.063)/(0.73 − 1.17·e_mk/t)",
            "N_Rd = Φ_m·t·f_d",
        ),
        assumptions=(
            "Floor and roof hold the wall as hinges, so the strip from floor to floor has a moment of W·h²/8.",
            "Wind and vertical moments act to the same side, which is the safe choice.",
        ),
        limitations=(
            EC_SCOPE,
            "Check the ends of the wall with mechanical/J-2401.",
            "The load above an opening goes to the walls beside it; add it there.",
            "Annexes G and I are informative; your National Annex may replace them.",
        ),
        sources=(
            en1996("Annex I", "Equation I.1 for the part of the wind."),
            en1996("6.4.2, 6.1.2.2, Annex G", "Check with the factor Φ, eccentricity and creep, equations G.1 to G.4."),
        ),
        related=(
            "mechanical/J-2401",
            "mechanical/J-2404",
            "mechanical/J-1308",
            "mechanical/J-1307",
        ),
        formula=_formula,
    )
)
