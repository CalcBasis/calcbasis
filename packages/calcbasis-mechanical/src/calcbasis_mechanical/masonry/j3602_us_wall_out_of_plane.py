"""mechanical/J-3602 — reinforced masonry wall under wind and an eccentric load (US manual, 1992)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    US_LOADS,
    US_SCOPE,
    US_STEEL_MODULUS,
    US_STEEL_STRESS,
    US_STRENGTH,
    block_wall,
    root_stress,
    scope_error,
    tm5809,
    us_cracked,
    us_cracked_inertia,
    us_flexure_stress,
    us_modulus,
    us_rise,
    us_shear_stress,
    wrong,
)

CALC_ID = "mechanical/J-3602"


def _formula(v, ctx):
    height, thickness, spacing, depth = v["height"], v["thickness"], v["spacing"], v["effective_depth"]
    shell, web = v["face_shell"], v["grouted_width"]
    if 2.0 * shell >= thickness or depth >= thickness or web > spacing * (1.0 + 1e-9):
        raise wrong(CALC_ID, "the parts of the wall do not fit together.", "Check thickness, shell, depth and spacing.")
    slender = 1000.0 * height / v["nominal_thickness"]
    if slender >= 40.0:
        raise scope_error(CALC_ID, "the wall is 40 times as high as thick or more.", "Use a thicker wall.")
    strength, rise = v["masonry_strength"], us_rise(v)
    modulus = us_modulus(strength)
    modular = US_STEEL_MODULUS / modulus
    width = min(spacing, 6.0 * v["nominal_thickness"], 1219.2)
    solid, gross = block_wall(thickness, shell, web, spacing, width)
    flange = shell / depth
    k, j, factor = us_cracked(modular * v["steel_area"] / (width * depth), flange)
    masonry = factor * us_flexure_stress(strength) * rise * width * depth**2 / 1e6
    steel = US_STEEL_STRESS * rise * v["steel_area"] * j * depth / 1e6

    load, along = v["lateral_load"], spacing / 1000.0
    top = v["axial_load"] * v["eccentricity"] / 1000.0  # kN*m/m
    sign = 1.0 if v["moments"] == "add" else -1.0
    reaction = 0.5 * load * height + sign * top / height
    place, moment = height, top
    if load > 0.0 and 0.0 < reaction / load < height and reaction**2 / (2.0 * load) >= top:
        place = reaction / load
        moment = reaction**2 / (2.0 * load)
    moment *= along
    out = {}
    if slender > 24.0:
        above = (v["axial_load"] + 0.5 * v["wall_weight"] * height) * along  # kN
        first = abs(load * height**2 / 8.0 + sign * top / 2.0) * along
        cracking = root_stress(strength, 2.5) * 2.0 * gross / thickness / 1e6
        cracked = us_cracked_inertia(width, depth, v["steel_area"], modular, k, shell)
        soft = 5.0 * height**2 / 48.0 / modulus * 1e9  # m of deflection for each kN*m/mm⁴
        # Δ = a + s·above·Δ on each of the two straight branches
        deflection = -1.0
        if above * soft / gross < 1.0:
            deflection = soft * first / gross / (1.0 - above * soft / gross)
        if deflection < 0.0 or first + above * deflection > cracking:
            if above * soft / cracked >= 1.0:
                raise scope_error(
                    CALC_ID, "the cracked wall buckles under the load.", "Use a thicker wall or more bars."
                )
            start = soft * (cracking / gross + (first - cracking) / cracked)
            deflection = start / (1.0 - above * soft / cracked)
        moment += above * deflection
        out["deflection"] = 1000.0 * deflection
    axial = (v["axial_load"] + v["wall_weight"] * (height - place)) / solid
    allowed = 0.20 * strength * (1.0 - (slender / 40.0) ** 3) * rise
    shear = abs(reaction) * spacing / (web * depth)
    foot = abs(load * height - reaction) * spacing / (web * depth)
    shear = max(shear, foot)
    use = max(axial / allowed + moment / masonry, moment / steel, shear / (us_shear_stress(strength) * rise))
    if use > 1.0:
        ctx.warn("overloaded", "At least one check of the wall is not met.")
    return {
        "utilization": use,
        "moment": moment,
        "moment_place": place,
        "reaction": reaction,
        "masonry_moment": masonry,
        "steel_moment": steel,
        "axial_stress": axial,
        "allowed_axial_stress": allowed,
        "shear_stress": shear,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced masonry wall under wind and an eccentric load (US manual, 1992)",
        version="1.0.0",
        summary="Reinforced wall of hollow blocks between floor and roof with wind on its face and a load off its centre: moment, second-order effect for slender walls, axial stress and shear.",
        keywords=(
            "block wall",
            "wind",
            "psf of wind",
            "high wall",
            "number 6 bars",
            "out-of-plane",
            "P-delta",
            "eccentric load",
            "slender wall",
            "平面外",
            "P-Δ",
            "偏心荷载",
            "风荷载",
            "masonry",
            "砌体结构",
            "TM 5-809-3",
            "CMU",
            "concrete block",
        ),
        inputs=(
            Param(
                "height",
                "Height of the wall between its supports.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness", "Real thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "nominal_thickness",
                "Nominal thickness of the wall, for example 12 inch.",
                unit="mm",
                symbol="t_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "face_shell",
                "Thickness of one face shell.",
                unit="mm",
                symbol="t_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "grouted_width",
                "Width along the wall that is solid at each bar.",
                unit="mm",
                symbol="b_w",
                required=False,
                default=190.5,
                default_reason="7.5 inch, one cell with its webs",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing", "Spacing of the upright bars.", unit="mm", symbol="S", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "effective_depth",
                "Compressed face to the centre of the bars.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_area",
                "Area of the bars in tension at one spacing.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            US_STRENGTH,
            Param("lateral_load", "Wind or other load on the face of the wall.", unit="kPa", symbol="w", hard_min=0.0),
            Param("axial_load", "Load on top of the wall.", unit="kN/m", symbol="P", hard_min=0.0),
            Param("eccentricity", "Load on top to the middle of the wall.", unit="mm", symbol="e", hard_min=0.0),
            Param(
                "moments",
                "add: the moment of the load on top adds to that of the wind. oppose: it works against it. Check both for an outer wall.",
                kind="choice",
                choices=("add", "oppose"),
                required=False,
                default="add",
                default_reason="the worse case",
            ),
            Param(
                "wall_weight", "Weight of the wall for each area of its face.", unit="kPa", symbol="w_2", hard_min=0.0
            ),
            US_LOADS,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("moment", "Largest moment at one spacing, with the second-order part.", "kN*m", "M"),
            Output("moment_place", "Height of the largest moment above the foot.", "m", "x"),
            Output("reaction", "Force at the foot of the wall for each metre.", "kN/m", "R_a"),
            Output("masonry_moment", "Allowable moment of the masonry at one spacing.", "kN*m", "M_rm"),
            Output("steel_moment", "Allowable moment of the steel at one spacing.", "kN*m", "M_rs"),
            Output("axial_stress", "Axial stress at that place.", "MPa", "f_a"),
            Output("allowed_axial_stress", "Allowable axial stress.", "MPa", "F_a"),
            Output("shear_stress", "Shear stress at the foot.", "MPa", "f_v"),
            Output("deflection", "Deflection at mid-height, where the second-order effect counts.", "mm", "Δ"),
        ),
        formulas=(
            "R_a = w·h/2 ± P·e/h, x = R_a/w, M = S·R_a²/(2·w)",
            "f_a/F_a + M/M_rm ≤ 1, M/M_rs ≤ 1",
            "f_a = (P + w_2·(h - x))/A_e, F_a = 0.2·f_m·(1 - (h/(40·t_n))³)",
            "h/t_n > 24: Δ = 5·h²/(48·E_m)·(min(M_h, M_cr)/I_g + max(0, M_h - M_cr)/I_cr)",
        ),
        assumptions=(
            "The wall is hinged at floor and roof.",
            "The two face shells and the grouted cells carry the axial load.",
            "The compressed width is the spacing of the bars, at most 6 nominal thicknesses or 48 inch (running bond).",
            "The second-order effect counts above 24 nominal thicknesses. The load on top and half the wall weight act on the deflection at mid-height, and this part is added to the largest moment.",
            "The relief of the steel by the axial load is left out, which the manual calls safe.",
            "The shear is checked at the end with the larger force.",
        ),
        limitations=(
            US_SCOPE,
            "Check the wall also without wind, with the full load on top, and with the least load on top together with the wind.",
            "Bars must lie so that both directions of the wind are covered.",
            "Strips beside openings take load from the opening too. Give them as a wall with a larger load.",
        ),
        sources=(
            tm5809("6-4, equations 6-1 to 6-17", "Moments, axial stress, combined stresses and shear."),
            tm5809("6-5, equations 6-18 and 6-19", "Deflection for the second-order effect."),
            tm5809("5-4, equations 5-16 to 5-20, 5-24 and 5-25", "Section and allowable axial stress."),
        ),
        related=(
            "mechanical/J-3601",
            "mechanical/J-1112",
            "mechanical/J-3603",
        ),
        formula=_formula,
    )
)
