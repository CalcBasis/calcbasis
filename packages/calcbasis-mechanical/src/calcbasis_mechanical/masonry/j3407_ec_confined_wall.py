"""mechanical/J-3407 — confined masonry wall in bending and shear (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    EC_DESIGN_STRENGTH,
    EC_MATERIAL_FACTOR,
    EC_PERPENDS,
    EC_SCOPE,
    ec_shear_strength,
    en1996,
    scope_error,
    wrong,
)

CALC_ID = "mechanical/J-3407"


def _formula(v, ctx):
    length, thickness, force = 1000.0 * v["wall_length"], v["wall_thickness"], 1000.0 * v["vertical_force"]
    useful = length - v["bar_distance"]
    if v["masonry_length"] >= v["wall_length"] or useful <= length / 2.0:
        raise wrong(
            CALC_ID,
            "the masonry must be shorter than the wall, and the bars must lie in its outer half.",
            "Check masonry_length and bar_distance.",
        )
    tension = v["bar_area"] * v["bar_strength"]
    block = (force + tension) / (v["strength"] * thickness)
    axis = block / 0.8
    strain = (0.0035 if v["unit_group"] == "group_1" else 0.002) * (useful - axis) / axis
    if strain < v["bar_strength"] / 200000.0:
        raise scope_error(
            CALC_ID,
            "the bars do not yield before the masonry crushes.",
            "Use fewer bars, a smaller vertical force, or a longer or stronger wall.",
        )
    bending = tension * (useful - length / 2.0) + (force + tension) * (length - block) / 2.0
    stress = force / (thickness * length)
    strength, _ = ec_shear_strength(v["initial_strength"], stress, v["unit_strength"], v["perpend_joints"])
    masonry = strength / v["material_factor"] * thickness * v["masonry_length"]
    out = {
        "moment_resistance": bending / 1e6,
        "shear_resistance": masonry + v["concrete_shear"],
        "masonry_shear": masonry,
        "compressed_depth": block / 1000.0,
        "shear_strength": strength,
        "bar_strain": strain,
    }
    out["utilization"] = max(v["moment"] / out["moment_resistance"], v["shear_force"] / out["shear_resistance"])
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The moment or the shear force is above what the wall carries.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Confined masonry wall in bending and shear (Eurocode 6)",
        version="1.0.0",
        summary="Moment and shear force in its plane that a masonry wall between concrete tie columns carries together with a vertical load.",
        keywords=(
            "confined masonry",
            "tie columns",
            "confining elements",
            "in-plane bending",
            "约束砌体",
            "构造柱",
            "约束构件",
            "平面内受弯",
            "受剪承载力",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param("moment", "Design moment in the plane of the wall.", unit="kN*m", symbol="M_Ed", hard_min=0.0),
            Param(
                "shear_force", "Design shear force in the plane of the wall.", unit="kN", symbol="V_Ed", hard_min=0.0
            ),
            Param(
                "vertical_force",
                "Design vertical force on the wall, at its centre.",
                unit="kN",
                symbol="N_Ed",
                hard_min=0.0,
            ),
            Param(
                "wall_length",
                "Length of the wall with its tie columns.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "masonry_length",
                "Length of the masonry between the tie columns.",
                unit="m",
                symbol="l_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "bar_area",
                "Bars in the tie column on the tension side.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_distance",
                "Distance of these bars from the end of the wall.",
                unit="mm",
                symbol="a_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_strength",
                "Design strength of the bars: the characteristic strength over 1.15.",
                unit="MPa",
                symbol="f_yd",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_DESIGN_STRENGTH,
            Param(
                "unit_group",
                "group_1: units of Group 1, crushing strain 0.0035. other: Groups 2 to 4, 0.002.",
                kind="choice",
                choices=("group_1", "other"),
            ),
            Param(
                "initial_strength",
                "Characteristic initial shear strength (mechanical/J-1103).",
                unit="MPa",
                symbol="f_vk0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unit_strength",
                "Normalised compressive strength of the units (mechanical/J-1102).",
                unit="MPa",
                symbol="f_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            EC_PERPENDS,
            EC_MATERIAL_FACTOR,
            Param(
                "concrete_shear",
                "Design shear resistance of the concrete of the tie columns, without their bars, to EN 1992-1-1.",
                unit="kN",
                symbol="V_c",
                required=False,
                default=0.0,
                default_reason="left out, on the safe side",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Larger of the two utilizations. Safe up to 1.", "1", "u"),
            Output("moment_resistance", "Moment that the wall carries with this vertical force.", "kN*m", "M_Rd"),
            Output("shear_resistance", "Shear force that the wall carries.", "kN", "V_Rd"),
            Output("masonry_shear", "Part of the masonry.", "kN", "V_m"),
            Output("compressed_depth", "Depth of the stress block.", "m", "y"),
            Output("shear_strength", "Characteristic shear strength of the masonry.", "MPa", "f_vk"),
            Output("bar_strain", "Strain of the bars when the masonry crushes.", "1", "ε_s"),
        ),
        formulas=(
            "y = (N_Ed + A_s·f_yd)/(f_d·t)",
            "M_Rd = A_s·f_yd·(L/2 − a_s) + f_d·t·y·(L − y)/2",
            "ε_s = ε_mu·(L − a_s − x)/x ≥ f_yd/E_s, x = y/0.8",
            "V_Rd = f_vk/γ_M·t·l_c + V_c",
            "f_vk = f_vk0 + 0.4·N_Ed/(t·L) ≤ 0.065·f_b",
            "unfilled upright joints: 0.5·f_vk0 and 0.045·f_b",
        ),
        assumptions=(
            "The stress block has the strength of the masonry, also in the tie column; bars in compression do not count.",
            "The block reaches over 0.8 of the depth in compression, as in EN 1992-1-1.",
            "The vertical force spreads evenly over the wall for the shear strength.",
        ),
        limitations=(
            EC_SCOPE,
            "The tie columns are cast after the masonry and tied to it, with columns and beams at most 4 m apart and at both sides of openings above 1.5 m².",
            "The horizontal bars of the wall are not counted.",
            "Buckling under the vertical load needs its own check (mechanical/J-2401).",
        ),
        sources=(
            en1996(
                "6.9.2, 6.6.1", "Stress block of the masonry strength, and the sum of masonry and concrete in shear."
            ),
            en1996("3.6.2, 8.4", "Shear strength of the masonry and the detailing of confined masonry."),
        ),
        related=(
            "mechanical/J-2403",
            "mechanical/J-3205",
            "mechanical/J-4003",
            "mechanical/J-3401",
        ),
        formula=_formula,
    )
)
