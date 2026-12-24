"""mechanical/R-8703 — Column in a steel cage: seismic strengthening (JGJ 116)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive

CALC_ID = "mechanical/R-8703"
jgj116 = _read(
    "JGJ 116-2009, Technical specification for seismic strengthening of buildings",
    _MOHURD,
    2009,
    _LIBRARY + "49ab2905c2.html",
)


def _formula(v, ctx):
    b, h = v["width"], v["height"]
    leg, thick = v["angle_leg"], v["angle_thickness"]
    if thick >= leg / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the angle is thicker than half its leg.",
            hint="Give the leg and the thickness of an equal angle.",
        )
    # equal angle made of two rectangles, without the roundings
    area = thick * (2.0 * leg - thick)
    centre = (leg**2 + leg * thick - thick**2) / (2.0 * (2.0 * leg - thick))
    own = (thick * leg**3 + (leg - thick) * thick**3) / 3.0 - area * centre**2
    mixed = thick * leg * (thick / 2.0 - centre) * (leg / 2.0 - centre)
    mixed += thick * (leg - thick) * ((leg + thick) / 2.0 - centre) * (thick / 2.0 - centre)
    small = math.sqrt((own - abs(mixed)) / area)
    away = h / 2.0 + thick - centre
    cage = 4.0 * (own + area * away**2)
    side = 2.0 * area
    batten = 2.0 * v["batten_width"] * v["batten_thickness"]
    stiffness = v["old_stiffness"] + 0.5 * v["steel_modulus"] * cage / 1e9
    moment = v["old_moment_strength"] + 0.7 * side * v["steel_yield"] * h / 1e6
    shear = v["old_shear_strength"] + 0.7 * v["steel_yield"] * batten / v["batten_spacing"] * h / 1e3
    most = min(40.0 * small, 400.0)
    if leg < 50.0 or thick < 6.0:
        ctx.warn("small_angle", "The angles should be 50 × 6 mm at least.")
    if v["batten_width"] < 40.0 or v["batten_thickness"] < 4.0:
        ctx.warn("small_batten", "The battens should be 40 × 4 mm at least.")
    if v["batten_spacing"] > most * (1.0 + 1e-9):
        ctx.warn("wide_battens", "The battens are too far apart.")
    if 2.0 * leg > min(b, h):
        ctx.warn("angles_meet", "The angles of one side would touch each other.")
    result = {
        "stiffness": stiffness,
        "moment_strength": moment,
        "shear_strength": shear,
        "stiffness_gain": 100.0 * (stiffness / v["old_stiffness"] - 1.0),
        "cage_inertia": cage / 1e4,
        "angle_area": area,
        "side_area": side,
        "smallest_radius": small,
        "largest_spacing": most,
        "batten_area": batten,
    }
    for name, strength in (("moment", moment), ("shear", shear)):
        if v[name] is not None:
            result[f"{name}_utilization"] = 100.0 * v[name] / strength
            if v[name] > strength * (1.0 + 1e-9):
                ctx.warn(f"{name}_too_large", f"The {name} is still above the strength.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column in a steel cage: seismic strengthening (JGJ 116)",
        version="1.0.0",
        summary="Stiffness, bending strength and shear strength of an old concrete frame column with steel angles at its corners and battens between them, and the limits of the angles and battens, to JGJ 116.",
        keywords=(
            "seismic strengthening",
            "steel cage",
            "steel jacketing",
            "steel angles",
            "battens",
            "column",
            "retrofit",
            "抗震加固",
            "钢构套",
            "外包角钢",
            "缀板",
            "柱加固",
            "JGJ 116",
        ),
        inputs=(
            positive("width", "Width of the old column, across the direction that is checked.", "mm", "b"),
            positive("height", "Height of the old column in the direction that is checked.", "mm", "h"),
            positive("old_stiffness", "Bending stiffness of the old column section.", "kN*m**2", "K_0"),
            not_negative("old_moment_strength", "Bending strength of the old column as it is now.", "kN*m", "M_y0"),
            not_negative("old_shear_strength", "Shear strength of the old column as it is now.", "kN", "V_y0"),
            positive("angle_leg", "Leg of the equal angles, one at each corner.", "mm", "c"),
            positive("angle_thickness", "Thickness of the angles.", "mm", "t"),
            positive("batten_width", "Width of the battens along the column.", "mm", "b_v"),
            positive("batten_thickness", "Thickness of the battens.", "mm", "t_v"),
            positive("batten_spacing", "Spacing of the battens, from centre to centre.", "mm", "s"),
            Param(
                "steel_yield",
                "Yield strength of angles and battens.",
                unit="MPa",
                symbol="f_ay",
                default=235.0,
                default_reason="Q235 up to 16 mm",
                hard_min=200.0,
                hard_max=460.0,
            ),
            Param(
                "steel_modulus",
                "Modulus of the steel.",
                unit="MPa",
                symbol="E_a",
                default=206000.0,
                default_reason="steel",
                hard_min=190000.0,
                hard_max=210000.0,
            ),
            positive("moment", "Moment that the column must take.", "kN*m", "M", False),
            positive("shear", "Shear force that the column must take.", "kN", "V", False),
        ),
        outputs=(
            Output("stiffness", "Bending stiffness after the work.", "kN*m**2", "K"),
            Output("moment_strength", "Bending strength after the work.", "kN*m", "M_y"),
            Output("shear_strength", "Shear strength after the work.", "kN", "V_y"),
            Output("moment_utilization", "Moment against the strength.", "percent", "η_M"),
            Output("shear_utilization", "Shear force against the strength.", "percent", "η_V"),
            Output("stiffness_gain", "Gain in stiffness.", "percent", "g"),
            Output(
                "cage_inertia",
                "Second moment of area of the four angles about the centre of the column.",
                "cm**4",
                "I_a",
            ),
            Output("angle_area", "Area of one angle.", "mm**2", "A_1"),
            Output("side_area", "Area of the angles on one side.", "mm**2", "A_a"),
            Output("smallest_radius", "Smallest radius of gyration of one angle.", "mm", "i_min"),
            Output("largest_spacing", "Largest spacing of the battens.", "mm", "s_max"),
            Output("batten_area", "Area of the two battens in one section.", "mm**2", "A_v"),
        ),
        formulas=(
            "K = K_0 + 0.5·E_a·I_a",
            "M_y = M_y0 + 0.7·A_a·f_ay·h, A_a = 2·A_1",
            "V_y = V_y0 + 0.7·f_ay·A_v/s·h, A_v = 2·b_v·t_v",
            "I_a = 4·(I_1 + A_1·(h/2 + t − z)²), z the distance from the back of the angle to its centre",
            "A_1 = t·(2·c − t)",
            "s_max = min(40·i_min, 400 mm)",
            "η_M = M/M_y, η_V = V/V_y",
        ),
        assumptions=(
            "The angles lie tight on the old column. The glue layer of 3 to 5 mm is not counted.",
            "The angle is taken as two rectangles. Its roundings are left out.",
        ),
        limitations=(
            "Follows JGJ 116-2009. Clause 6.3.4 on steel cages was replaced by GB 55008-2021 and is not used here. The formulas of 6.3.5 are still in force.",
            "The formulas belong to the check of the building with its storey strength (mechanical/R-8702). For a normal design use GB 50367 (mechanical/R-8505).",
            "The strength of the old column comes from GB 50023 for old buildings, or from GB/T 50010.",
            "The angles must run through the floors and be fixed in the foundation and in the joint. Otherwise they do not work there.",
            "For beams the code takes 0.8 times the strength of the steel. Beams are not covered here.",
        ),
        sources=(
            jgj116(
                "6.3.5", "Stiffness and strength of columns in a steel cage, least sizes and spacing of the battens."
            ),
        ),
        related=(
            "mechanical/R-8505",
            "mechanical/R-8702",
            "mechanical/R-8610",
            "mechanical/R-8503",
        ),
        formula=_formula,
    )
)
