"""mechanical/R-5301 — Equivalent stiffness of a concrete wall with or without openings."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    gb50010,
    need_together,
    statics,
)

CALC_ID = "mechanical/R-5301"
# top deflection of a cantilever: load·H³ over (bending factor·EI) and shear factor·load·H, load = total shear at the foot
LOADS = {"uniform": (8.0, 0.5), "triangle": (60.0 / 11.0, 2.0 / 3.0), "top": (3.0, 1.0)}


def _formula(v, ctx):
    length, t, height = v["length"] / 1000.0, v["thickness"] / 1000.0, v["total_height"]
    modulus = v["modulus"] * 1e6
    shear_modulus = 0.4 * modulus
    area, inertia = length * t, t * length**3 / 12.0
    flex, slide = 1.0 / inertia, 1.2 / area
    result = {"solid_inertia": inertia, "solid_area": area}
    local = 0.0
    if need_together(
        CALC_ID,
        "Give all three for a wall with openings, or none.",
        opening_width=v["opening_width"],
        opening_height=v["opening_height"],
        storey_height=v["storey_height"],
    ):
        wide, high, storey = v["opening_width"] / 1000.0, v["opening_height"] / 1000.0, v["storey_height"]
        first = length / 2.0 + v["opening_offset"] / 1000.0 - wide / 2.0
        second = length - wide - first
        if first <= 0.0 or second <= 0.0 or high >= storey:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the opening must leave wall on both sides and above it.",
                hint="Check the sizes and the offset of the opening.",
            )
        part = high / storey
        cut_area = t * (first + second)
        centre = (first**2 / 2.0 + second * (length - second / 2.0)) / (first + second)
        cut = (
            t * (first**3 + second**3) / 12.0
            + t * first * (centre - first / 2.0) ** 2
            + t * second * (length - second / 2.0 - centre) ** 2
        )
        flex = part / cut + (1.0 - part) / inertia
        slide = 1.2 * (part / cut_area + (1.0 - part) / area)
        # both piers bend in double curvature over the height of the opening
        local = high**3 / (t * (first**3 + second**3)) / storey
        result["opening_inertia"] = cut
        result["opening_share"] = 100.0 * wide * high / (length * storey)
        if storey - high < wide:
            ctx.warn(
                "soft_lintel",
                "The lintel is lower than the opening is wide. It bends itself, so the wall is softer than this result.",
            )
    elif v["opening_offset"] != 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: opening_offset needs an opening.",
            hint="Give opening_width, opening_height and storey_height.",
        )
    bending, shearing = LOADS[v["load_kind"]]
    from_bending = height**3 * flex / (bending * modulus)
    from_shear = shearing * height * slide / shear_modulus
    from_piers = shearing * height * local / modulus
    whole = from_bending + from_shear + from_piers
    stiffness = height**3 / (bending * whole)
    result.update(
        {
            "equivalent_stiffness": stiffness / 1000.0,
            "equivalent_inertia": stiffness / modulus,
            "bending_part": 100.0 * from_bending / whole,
            "shear_part": 100.0 * from_shear / whole,
            "pier_part": 100.0 * from_piers / whole,
            "reduction": stiffness * 12.0 / (modulus * t * length**3),
        }
    )
    if v["force"] is not None:
        result["top_deflection"] = v["force"] * 1e3 * whole * 1000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent stiffness of a concrete wall with or without openings",
        version="1.0.0",
        summary="Bending stiffness that a cantilever wall seems to have once shear deformation counts, for a solid wall and for a wall with one row of openings, from beam theory.",
        keywords=(
            "equivalent stiffness",
            "shear deformation",
            "cantilever wall",
            "wall with openings",
            "shear wall stiffness",
            "等效刚度",
            "整体墙",
            "小开口整体墙",
            "剪力墙刚度",
            "等效抗弯刚度",
        ),
        inputs=(
            positive("length", "Length of the wall in its plane.", "mm", "L_w"),
            positive("thickness", "Thickness of the wall.", "mm", "b_w"),
            positive("total_height", "Height of the wall above its fixed foot.", "m", "H"),
            positive("modulus", "Modulus of elasticity of the concrete, for example 30000 MPa for C30.", "MPa", "E_c"),
            Param(
                "load_kind",
                "uniform: the same load over the height. triangle: a load that grows from zero at the foot, as in an earthquake. top: one force at the top.",
                kind="choice",
                choices=("uniform", "triangle", "top"),
                default="triangle",
                default_reason="close to an earthquake",
            ),
            positive("opening_width", "Width of the opening of every storey.", "mm", "b_o", False),
            positive("opening_height", "Height of the opening.", "mm", "h_o", False),
            positive("storey_height", "Height of a storey.", "m", "h_s", False),
            Param(
                "opening_offset",
                "Distance from the middle of the wall to the middle of the opening.",
                unit="mm",
                symbol="e_o",
                default=0.0,
                default_reason="an opening in the middle",
            ),
            positive("force", "Whole horizontal force on the wall, for its deflection.", "kN", "F", False),
        ),
        outputs=(
            Output("equivalent_stiffness", "Equivalent bending stiffness.", "kN*m**2", "B_e"),
            Output("equivalent_inertia", "Equivalent moment of inertia.", "m**4", "I_e"),
            Output("reduction", "Equivalent stiffness over that of the solid section in bending alone.", "1", "k_e"),
            Output("bending_part", "Part of the top deflection from bending.", "percent", "p_b"),
            Output("shear_part", "Part from shear deformation.", "percent", "p_s"),
            Output("pier_part", "Part from the bending of the piers beside the openings.", "percent", "p_p"),
            Output("solid_inertia", "Moment of inertia of the solid section.", "m**4", "I_1"),
            Output("solid_area", "Area of the solid section.", "m**2", "A_1"),
            Output("opening_inertia", "Moment of inertia at the openings.", "m**4", "I_2"),
            Output("opening_share", "Openings over the face of the wall.", "percent", "p_o"),
            Output("top_deflection", "Deflection at the top. Only with force.", "mm", "u_t"),
        ),
        formulas=(
            "B_e = E_c·I_e = H³/(k_b·u_1), u_1: deflection at the top for a whole force of 1",
            "u_1 = H³/(k_b·E_c)·m_I + k_v·H/(0.4·E_c)·1.2·m_A + k_v·H/E_c·m_p",
            "uniform: k_b = 8, k_v = 1/2; triangle: k_b = 60/11, k_v = 2/3; top: k_b = 3, k_v = 1",
            "solid wall: m_I = 1/I_1, m_A = 1/A_1, m_p = 0; I_1 = b_w·L_w³/12, A_1 = b_w·L_w",
            "openings, r = h_o/h_s: m_I = r/I_2 + (1 − r)/I_1, m_A = r/(b_w·(a_1 + a_2)) + (1 − r)/A_1",
            "piers a_1 and a_2 beside the opening: m_p = h_o³/(b_w·(a_1³ + a_2³)·h_s)",
            "k_e = I_e/I_1, u_t = F·u_1",
        ),
        assumptions=(
            "The wall is fixed at its foot and free at its top.",
            "The parts between the openings stay stiff, so both piers sway together.",
        ),
        limitations=(
            "The shear modulus is 0.4 times the modulus of elasticity (GB/T 50010, 4.1.5).",
            "Cracks are not counted. Use a lower modulus for a cracked wall.",
            "For large openings the lintels bend too. Then the wall acts like a frame and needs a frame analysis.",
        ),
        sources=(
            statics,
            gb50010("4.1.5", "Shear modulus over modulus of elasticity."),
        ),
        related=(
            "mechanical/R-5308",
            "mechanical/R-5305",
            "mechanical/R-4102",
        ),
        formula=_formula,
    )
)
