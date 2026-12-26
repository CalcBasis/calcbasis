"""mechanical/J-2202 — bending and shear of plain masonry (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, missing

CALC_ID = "mechanical/J-2202"


def _formula(v, ctx):
    b, h = v["width"], v["height"]
    if v["bending_strength"] is None and v["shear_strength"] is None:
        raise missing(CALC_ID, "a strength is needed.", "Give bending_strength, shear_strength or both.")
    if v["moment"] is not None and v["bending_strength"] is None:
        raise missing(CALC_ID, "the moment needs bending_strength.", "Take it from mechanical/J-1005.")
    if v["shear_force"] is not None and v["shear_strength"] is None:
        raise missing(CALC_ID, "the shear force needs shear_strength.", "Take it from mechanical/J-1005.")
    modulus, arm = b * h**2 / 6.0, 2.0 * h / 3.0
    out = {"section_modulus": modulus, "lever_arm": arm}
    worst = 0.0
    if v["bending_strength"] is not None:
        out["moment_capacity"] = v["bending_strength"] * modulus / 1e6
        if v["moment"] is not None:
            out["moment_utilization"] = v["moment"] / out["moment_capacity"]
            worst = max(worst, out["moment_utilization"])
    if v["shear_strength"] is not None:
        out["shear_capacity"] = v["shear_strength"] * b * arm / 1000.0
        if v["shear_force"] is not None:
            out["shear_utilization"] = v["shear_force"] / out["shear_capacity"]
            worst = max(worst, out["shear_utilization"])
    if worst > 1.0:
        ctx.warn("overloaded", "The section is overloaded. Use a thicker wall, closer supports or reinforcement.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending and shear of plain masonry (GB 50003)",
        version="1.0.0",
        summary="Bending moment and shear force that a rectangular section of plain masonry carries by the tensile and shear strength of its joints, for walls under earth, water or wind and for tank walls.",
        keywords=(
            "masonry bending",
            "flexural strength",
            "plain masonry",
            "section modulus",
            "shear capacity",
            "lever arm",
            "砌体受弯",
            "受弯承载力",
            "受剪承载力",
            "弯曲抗拉",
            "截面抵抗矩",
            "内力臂",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "height",
                "Side of the section in the direction of bending: the thickness of a wall.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the section.",
                unit="mm",
                symbol="b",
                required=False,
                default=1000.0,
                default_reason="a strip of 1 m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Design bending moment.",
                unit="kN*m",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_force",
                "Design shear force.",
                unit="kN",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design tensile strength in bending, from mechanical/J-1005: along bed joints for a wall that spans upwards, along toothed joints for one that spans sideways.",
                unit="MPa",
                symbol="f_tm",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Design shear strength, from mechanical/J-1005.",
                unit="MPa",
                symbol="f_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("moment_capacity", "Moment that the section carries.", "kN*m", "M_u"),
            Output("shear_capacity", "Shear force that the section carries.", "kN", "V_u"),
            Output("moment_utilization", "Moment over the moment that the section carries.", "1", "u_M"),
            Output("shear_utilization", "Shear force over the shear force that the section carries.", "1", "u_V"),
            Output("section_modulus", "Section modulus.", "mm**3", "W"),
            Output("lever_arm", "Lever arm for the shear.", "mm", "z"),
        ),
        formulas=(
            "M ≤ M_u = f_tm·W, W = b·h²/6",
            "V ≤ V_u = f_v·b·z, z = 2·h/3",
        ),
        assumptions=(
            "The section is uncracked, and the stress runs in a straight line across it.",
            "The strengths contain their adjustment factors.",
        ),
        limitations=(
            SCOPE,
            "The help of axial compression is not counted. Where it matters use mechanical/J-2001 with the eccentricity.",
            "Plain masonry in bending fails without warning. Avoid it where people or water depend on it.",
        ),
        sources=(gb50003("5.4.1, 5.4.2", "Eq. 5.4.1, 5.4.2-1 and 5.4.2-2, and the lever arm of a rectangle."),),
        related=(
            "mechanical/J-1005",
            "mechanical/J-1303",
            "mechanical/J-2001",
            "mechanical/J-2203",
        ),
        formula=_formula,
    )
)
