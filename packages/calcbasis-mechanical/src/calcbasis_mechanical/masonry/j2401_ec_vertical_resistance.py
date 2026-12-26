"""mechanical/J-2401 — masonry wall under vertical load (Eurocode 6)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996, scope_error

CALC_ID = "mechanical/J-2401"


def _formula(v, ctx):
    thickness, height = v["wall_thickness"], 1000.0 * v["effective_height"]
    slenderness = height / (v["effective_thickness"] or thickness)
    strength = v["strength"]
    if v["loaded_length"] is not None:
        strength *= min(1.0, 0.7 + 3.0 * v["loaded_length"] * thickness / 1000.0)
    start = height / 450.0
    end = max(1000.0 * v["end_moment"] / v["end_force"] + v["end_wind_eccentricity"] + start, 0.05 * thickness)
    middle = 1000.0 * v["middle_moment"] / v["middle_force"] + v["middle_wind_eccentricity"] + start
    if slenderness > 15.0:
        middle += 0.002 * v["creep_coefficient"] * slenderness * math.sqrt(thickness * middle)
    middle = max(middle, 0.05 * thickness)
    if max(end, middle) >= 0.5 * thickness:
        raise scope_error(
            CALC_ID,
            "the load acts outside the wall, so plain masonry cannot carry it.",
            "Lower the moment, or make the wall thicker.",
        )
    end_factor = 1.0 - 2.0 * end / thickness
    bend = max(slenderness / math.sqrt(v["modulus_ratio"]) - 0.063, 0.0) / (0.73 - 1.17 * middle / thickness)
    middle_factor = (1.0 - 2.0 * middle / thickness) * math.exp(-(bend**2) / 2.0)
    out = {
        "end_capacity": end_factor * thickness * strength,
        "middle_capacity": middle_factor * thickness * strength,
        "end_factor": end_factor,
        "middle_factor": middle_factor,
        "end_eccentricity": end,
        "middle_eccentricity": middle,
        "slenderness": slenderness,
    }
    out["utilization"] = max(v["end_force"] / out["end_capacity"], v["middle_force"] / out["middle_capacity"])
    if slenderness > 27.0:
        ctx.warn("too_slender", "The slenderness ratio is above 27, the limit for walls under vertical load.")
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The vertical load is above what the wall carries.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Masonry wall under vertical load (Eurocode 6)",
        version="1.0.0",
        summary="Vertical load that a masonry wall carries at its ends and at mid height, with eccentricity, slenderness and creep.",
        keywords=(
            "masonry wall capacity",
            "vertical load",
            "capacity reduction factor",
            "eccentricity",
            "buckling",
            "creep",
            "墙体受压承载力",
            "偏心",
            "折减系数",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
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
                "Effective thickness (mechanical/J-1308). Without it the thickness of the wall.",
                unit="mm",
                symbol="t_ef",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_DESIGN_STRENGTH,
            Param(
                "end_force",
                "Design load per metre at the top or bottom of the wall, whichever is worse.",
                unit="kN/m",
                symbol="N_id",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_moment", "Design moment per metre there, from the floor.", unit="kN", symbol="M_id", hard_min=0.0
            ),
            Param(
                "middle_force",
                "Design load per metre at mid height.",
                unit="kN/m",
                symbol="N_md",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "middle_moment",
                "Largest design moment per metre at mid height.",
                unit="kN",
                symbol="M_md",
                hard_min=0.0,
            ),
            Param(
                "end_wind_eccentricity",
                "Eccentricity from horizontal loads at the end.",
                unit="mm",
                symbol="e_he",
                required=False,
                default=0.0,
                default_reason="no wind on this wall",
                hard_min=0.0,
            ),
            Param(
                "middle_wind_eccentricity",
                "Eccentricity from horizontal loads at mid height.",
                unit="mm",
                symbol="e_hm",
                required=False,
                default=0.0,
                default_reason="no wind on this wall",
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
                "Elastic modulus over characteristic strength, E/f_k.",
                symbol="K_E",
                required=False,
                default=1000.0,
                default_reason="the value that EN 1996-1-1 recommends",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loaded_length",
                "Length of a short wall or pier. Below a section of 0.1 m² its strength is reduced.",
                unit="m",
                symbol="l_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Larger of the two loads over what the wall carries there.", "1", "u"),
            Output("end_capacity", "Load per metre that the wall carries at its end.", "kN/m", "N_Rd,i"),
            Output("middle_capacity", "Load per metre that the wall carries at mid height.", "kN/m", "N_Rd,m"),
            Output("end_factor", "Reduction factor at the end.", "1", "Φ_i"),
            Output("middle_factor", "Reduction factor at mid height.", "1", "Φ_m"),
            Output("end_eccentricity", "Eccentricity at the end.", "mm", "e_i"),
            Output("middle_eccentricity", "Eccentricity at mid height with creep.", "mm", "e_mk"),
            Output("slenderness", "Slenderness ratio.", "1", "λ"),
        ),
        formulas=(
            "N_Ed ≤ N_Rd = Φ·t·f_d",
            "Φ_i = 1 − 2·e_i/t, e_i = M_id/N_id + e_he + e_init ≥ 0.05·t",
            "e_mk = e_m + e_k ≥ 0.05·t, e_m = M_md/N_md + e_hm + e_init, e_init = h_ef/450",
            "e_k = 0.002·φ·λ·√(t·e_m) for λ > 15, else 0, λ = h_ef/t_ef",
            "Φ_m = (1 − 2·e_mk/t)·exp(−u²/2), u = (λ/√K_E − 0.063)/(0.73 − 1.17·e_mk/t)",
            "f_d·(0.7 + 3·A) for A = l_w·t < 0.1 m²",
        ),
        assumptions=(
            "Moments and eccentricities all act to the same side, which is the safe choice.",
            "The initial eccentricity counts at the ends and at mid height.",
        ),
        limitations=(
            EC_SCOPE,
            "The moments from the floors come from a frame analysis or from Annex C of the code; they are an input.",
            "Check a cavity wall leaf by leaf, with the effective thickness of the whole wall.",
            "Annex G, used at mid height, is informative; your National Annex may replace it.",
        ),
        sources=(
            en1996("6.1.2, 5.5.1.1", "Equations 6.1 to 6.8 and the initial eccentricity."),
            en1996("Annex G", "Reduction factor at mid height, equations G.1 to G.4."),
        ),
        related=(
            "mechanical/J-1308",
            "mechanical/J-1101",
            "mechanical/J-2407",
            "mechanical/J-2402",
            "mechanical/J-2001",
        ),
        formula=_formula,
    )
)
