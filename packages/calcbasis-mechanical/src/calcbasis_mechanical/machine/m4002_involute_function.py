"""mechanical/M-4002 — involute function and its inverse."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import exactly_one, positive
from ._gear import INVOLUTE, inverse_involute, involute

CALC_ID = "mechanical/M-4002"


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "pressure_angle", "involute_value", "diameter")
    base = v["base_diameter"]
    if given == "pressure_angle":
        angle = math.radians(v["pressure_angle"])
    elif given == "involute_value":
        angle = inverse_involute(v["involute_value"])
    else:
        if base is None or v["diameter"] < base:
            raise CalcError(
                "missing_input" if base is None else "invalid_value",
                f"{CALC_ID}: a diameter needs the base diameter, and there is no involute inside the base circle.",
                hint="Give base_diameter, not larger than the diameter.",
            )
        angle = math.acos(base / v["diameter"])
    result = {
        "pressure_angle_result": math.degrees(angle),
        "involute_result": involute(angle),
        "roll_angle": math.degrees(math.tan(angle)),
        "diameter_ratio": 1.0 / math.cos(angle),
    }
    if base is not None:
        result["point_diameter"] = base / math.cos(angle)
        result["curvature_radius"] = base / 2.0 * math.tan(angle)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Involute function and its inverse",
        version="1.0.0",
        summary=(
            "inv α for a pressure angle, or the pressure angle for a value of the involute function or for a point on the "
            "flank, with the roll angle and the radius of curvature."
        ),
        keywords=(
            "involute function",
            "inverse involute",
            "inv alpha",
            "pressure angle from involute",
            "roll angle",
            "radius of curvature of tooth flank",
            "渐开线函数",
            "反渐开线",
            "展角",
            "压力角",
        ),
        inputs=(
            Param(
                "pressure_angle",
                "Pressure angle at the point. Give this, the involute value or the diameter.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=89.0,
            ),
            Param(
                "involute_value",
                "Value of the involute function, in radians.",
                unit="1",
                symbol="inv α",
                required=False,
                hard_min=0.0,
                hard_max=50.0,
            ),
            positive("diameter", "Diameter on which the point lies.", "mm", "d_y", required=False),
            positive(
                "base_diameter",
                "Base circle diameter. Needed with a diameter; otherwise it adds the diameter of the point.",
                "mm",
                "d_b",
                required=False,
            ),
        ),
        outputs=(
            Output("pressure_angle_result", "Pressure angle at the point.", "deg", "α"),
            Output("involute_result", "Involute function, in radians.", "1", "inv α"),
            Output("roll_angle", "Roll angle.", "deg", "ξ"),
            Output("diameter_ratio", "Diameter of the point over the base diameter.", "1", "d_y/d_b"),
            Output("point_diameter", "Diameter on which the point lies.", "mm", "d_y"),
            Output("curvature_radius", "Radius of curvature of the flank at the point.", "mm", "ρ"),
        ),
        formulas=(
            "inv α = tan α − α",
            "cos α = d_b/d_y",
            "ξ = tan α",
            "ρ = (d_b/2)·tan α",
        ),
        assumptions=("Transverse plane; use the transverse pressure angle for a helical gear.",),
        limitations=("One flank only, without modifications such as tip relief or crowning.",),
        sources=(INVOLUTE,),
        related=("mechanical/M-4003", "mechanical/M-4005", "mechanical/M-4012"),
        formula=_formula,
    )
)
