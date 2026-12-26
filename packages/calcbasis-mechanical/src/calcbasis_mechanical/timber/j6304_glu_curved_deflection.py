"""mechanical/J-6304 — deflection of a pitched curved glulam beam (GB/T 50708)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_SCOPE, gb50708, wrong

CALC_ID = "mechanical/J-6304"


def _formula(v, ctx):
    top, bottom = math.radians(v["top_angle"]), math.radians(v["bottom_angle"])
    if bottom > top:
        raise wrong(CALC_ID, "the soffit is steeper than the top.", "Check top_angle and bottom_angle.")
    if v["middle_depth"] < v["end_depth"]:
        raise wrong(CALC_ID, "the beam is deeper at its ends.", "Check end_depth and middle_depth.")
    depth = (v["end_depth"] + v["middle_depth"]) * (0.5 + 0.735 * math.tan(top))
    depth -= 1.41 * v["middle_depth"] * math.tan(bottom)
    if depth <= 0.0:
        raise wrong(CALC_ID, "the equivalent depth is not positive.", "Check the angles and depths.")
    span = 1000.0 * v["span"]
    moved = 5.0 * v["load"] * span**4 / (32.0 * v["modulus"] * v["width"] * depth**3)
    limit = span / v["limit_ratio"]
    if moved > limit * (1.0 + 1e-9):
        ctx.warn("too_soft", "The beam bends more than the limit.")
    return {"utilization": moved / limit, "deflection": moved, "equivalent_depth": depth, "limit": limit}


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a pitched curved glulam beam (GB/T 50708)",
        version="1.0.0",
        summary="Midspan deflection of a glued laminated beam with a curved soffit and a pitched top, from a beam of equal depth that bends as much.",
        keywords=(
            "pitched curved beam",
            "glulam deflection",
            "equivalent depth",
            "曲线梁",
            "变截面",
            "挠度",
            "等效高度",
            "GB/T 50708",
            "glulam",
            "胶合木",
            "木结构",
        ),
        inputs=(
            Param("span", "Span of the beam.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "load", "Even characteristic load.", unit="kN/m", symbol="q_k", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "end_depth", "Depth at the supports.", unit="mm", symbol="h_a", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "middle_depth",
                "Depth in the middle of the span.",
                unit="mm",
                symbol="h_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("top_angle", "Slope of the top.", unit="deg", symbol="θ_T", hard_min=0.0, hard_max=45.0),
            Param(
                "bottom_angle",
                "Slope of the soffit beside its curved part.",
                unit="deg",
                symbol="θ_B",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param("modulus", "Modulus of elasticity.", unit="MPa", symbol="E", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "limit_ratio",
                "Span over the allowed deflection.",
                symbol="n_l",
                required=False,
                default=250.0,
                default_reason="floor beams and roofs in general",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("deflection", "Deflection in the middle of the span.", "mm", "ω_c"),
            Output("equivalent_depth", "Depth of an even beam that bends as much.", "mm", "h_eq"),
            Output("limit", "Allowed deflection.", "mm", "w_lim"),
        ),
        formulas=(
            "h_eq = (h_a + h_b)·(0.5 + 0.735·tan θ_T) - 1.41·h_b·tan θ_B",
            "ω_c = 5·q_k·l⁴/(32·E·b·h_eq³) ≤ l/n_l",
        ),
        assumptions=("The beam rests on two hinged supports, is symmetric about the middle and carries an even load.",),
        limitations=(
            GLU_SCOPE,
            "The supports of such a beam also move apart as it bends. Leave room for it, or design for the thrust.",
            "Creep under long loads comes on top.",
            "Bending, shear and tension across the grain have their own checks (mechanical/J-6303).",
        ),
        sources=(gb50708("5.3.5", "Equations 5.3.5-1 and 5.3.5-2."),),
        related=(
            "mechanical/J-6303",
            "mechanical/J-6104",
            "mechanical/J-9205",
        ),
        formula=_formula,
    )
)
