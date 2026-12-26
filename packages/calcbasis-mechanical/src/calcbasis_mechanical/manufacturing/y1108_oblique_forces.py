"""mechanical/Y-1108 — oblique cutting: forces and chip flow."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import OBLIQUE, scope_error

CALC_ID = "mechanical/Y-1108"


def _formula(v, ctx):
    tilt = math.radians(v["inclination"])
    flow = tilt if v["chip_flow_angle"] is None else math.radians(v["chip_flow_angle"])
    shear, rake = math.radians(v["shear_angle"]), math.radians(v["normal_rake"])
    friction = math.atan(v["friction_coefficient"] * math.cos(flow))
    if shear + friction - rake >= math.radians(90.0):
        raise scope_error(
            CALC_ID,
            "the force points away from the shear plane.",
            "The shear angle does not fit the rake and friction.",
        )
    area = v["width"] * v["uncut_thickness"] / (math.cos(tilt) * math.sin(shear))
    along = math.tan(flow) * math.sin(friction)
    unit = v["shear_strength"] * area / math.hypot(math.cos(shear + friction - rake), along)
    across = math.cos(friction - rake)
    cut = unit * (across * math.cos(tilt) + along * math.sin(tilt))
    thrust = unit * math.sin(friction - rake)
    side = unit * (across * math.sin(tilt) - along * math.cos(tilt))
    if thrust < 0.0:
        ctx.warn("pulls_in", "The thrust force is negative: the tool is pulled into the work.")
    return {
        "cutting_force": cut,
        "thrust_force": thrust,
        "side_force": side,
        "resultant": math.sqrt(cut**2 + thrust**2 + side**2),
        "specific_force": cut / (v["width"] * v["uncut_thickness"]),
        "shear_area": area,
        "used_flow_angle": math.degrees(flow),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Oblique cutting: forces and chip flow",
        version="1.0.0",
        summary="The three force components of an edge that is inclined to the cutting speed, from the shear strength, the shear angle, the friction on the rake face and the direction in which the chip flows.",
        keywords=(
            "oblique cutting",
            "inclination angle",
            "chip flow angle",
            "axial force",
            "斜角切削",
            "刃倾角",
            "流屑角",
            "切削分力",
        ),
        inputs=(
            Param(
                "width",
                "Width of the cut, square to the cutting speed.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "uncut_thickness", "Uncut chip thickness.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "shear_strength",
                "Shear strength in the shear plane.",
                unit="MPa",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_angle",
                "Shear angle in the plane square to the edge.",
                unit="deg",
                symbol="φ_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            Param(
                "normal_rake",
                "Rake angle in the plane square to the edge.",
                unit="deg",
                symbol="α_n",
                hard_max=60.0,
                hard_min=-45.0,
            ),
            Param("inclination", "Inclination of the edge.", unit="deg", symbol="i", hard_max=75.0, hard_min=-75.0),
            Param("friction_coefficient", "Friction coefficient on the rake face.", symbol="μ", hard_min=0.0),
            Param(
                "chip_flow_angle",
                "Direction of the chip on the rake face, from the square to the edge. Without it the chip flows at the inclination (Stabler's rule).",
                unit="deg",
                symbol="η",
                required=False,
                hard_max=85.0,
                hard_min=-85.0,
            ),
        ),
        outputs=(
            Output("cutting_force", "Force along the cutting speed.", "N", "F_c"),
            Output("thrust_force", "Force square to the machined surface.", "N", "F_t"),
            Output("side_force", "Force across the cutting speed, along the machined surface.", "N", "F_r"),
            Output("resultant", "Whole force.", "N", "F"),
            Output("specific_force", "Cutting force over the section of the cut.", "MPa", "k_c"),
            Output("shear_area", "Area of the shear plane.", "mm**2", "A_s"),
            Output("used_flow_angle", "Chip flow angle used.", "deg", "η_u"),
        ),
        formulas=(
            "β_n = atan(μ·cos η)",
            "A_s = b·h/(cos i·sin φ_n)",
            "C = √(cos²(φ_n + β_n − α_n) + tan²η·sin²β_n)",
            "F_c = τ·A_s·(cos(β_n − α_n)·cos i + tan η·sin β_n·sin i)/C",
            "F_t = τ·A_s·sin(β_n − α_n)/C",
            "F_r = τ·A_s·(cos(β_n − α_n)·sin i − tan η·sin β_n·cos i)/C",
        ),
        assumptions=(
            "The chip shears in one thin plane, and the edge is sharp and straight.",
            "The friction on the rake face acts against the flow of the chip.",
        ),
        limitations=(
            "Rubbing on the flank and a rounded edge add a force that is not in here.",
            "The shear angle must come from a test or a shear angle relation: see mechanical/Y-1107.",
        ),
        sources=(OBLIQUE,),
        related=(
            "mechanical/Y-1101",
            "mechanical/Y-1102",
            "mechanical/Y-1107",
        ),
        formula=_formula,
    )
)
