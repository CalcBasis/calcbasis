"""mechanical/F-2104 — displacement of a swash plate axial piston pump."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import efficiency, exactly_one
from ._geometry import ESPOSITO_PUMPS, NPTEL_DISPLACEMENT, SPEED_OPTIONAL, delivered
from ._oil import positive

CALC_ID = "mechanical/F-2104"


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID,
        v,
        ("swash_angle", "wanted_displacement"),
        "Give the angle to get the displacement, or the displacement to get the angle.",
    )
    ring = v["pitch_circle_diameter"]
    area = v["piston_count"] * math.pi / 4.0 * v["piston_diameter"] ** 2
    if given == "swash_angle":
        stroke = ring * math.tan(math.radians(v["swash_angle"]))
    else:
        stroke = v["wanted_displacement"] * 1000.0 / area
    out = delivered(area * stroke / 1000.0, v)
    out["piston_stroke"] = stroke
    out["angle"] = math.degrees(math.atan(stroke / ring))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial piston pump displacement (swash plate)",
        version="1.0.0",
        summary=(
            "Geometric displacement of a swash plate axial piston pump or motor, V_g = z·π/4·d²·D·tan α, from the "
            "number and diameter of the pistons, their pitch circle and the angle of the plate; or the angle for a "
            "wanted displacement. Also the piston stroke and the flow at a speed."
        ),
        keywords=(
            "axial piston pump",
            "swash plate angle",
            "piston pump displacement",
            "piston stroke",
            "variable displacement",
            "offset angle",
            "轴向柱塞泵排量",
            "斜盘角度",
            "柱塞泵",
            "柱塞行程",
            "变量泵",
        ),
        inputs=(
            Param("piston_count", "Number of pistons, often 7 or 9.", symbol="z", whole=True, hard_min=1.0),
            positive("piston_diameter", "Diameter of a piston.", "mm", "d"),
            positive("pitch_circle_diameter", "Diameter of the circle on which the pistons lie.", "mm", "D"),
            Param(
                "swash_angle",
                "Angle of the swash plate from the plane at right angles to the shaft.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_max=45.0,
            ),
            positive(
                "wanted_displacement",
                "Displacement for which the angle is wanted, per revolution.",
                "cm**3/rev",
                "V_w",
                required=False,
            ),
            SPEED_OPTIONAL,
            efficiency(
                "volumetric_efficiency",
                "Volumetric efficiency of the pump.",
                "η_v",
                required=False,
                default=1.0,
                default_reason="theoretical flow without leakage",
            ),
        ),
        checks=(
            Check(
                "pistons_fit",
                "hard",
                "The pistons do not fit on the pitch circle.",
                lambda v: (
                    v["piston_count"] < 2
                    or v["pitch_circle_diameter"] * math.sin(math.pi / v["piston_count"]) > v["piston_diameter"]
                ),
                hint="Check the number of pistons, their diameter and the pitch circle.",
            ),
        ),
        outputs=(
            Output("displacement", "Geometric displacement per revolution.", "cm**3/rev", "V_g"),
            Output("angle", "Angle of the swash plate.", "deg", "α"),
            Output("piston_stroke", "Stroke of a piston.", "mm", "h"),
            Output("flow", "Flow at the speed, with the volumetric efficiency.", "L/min", "Q"),
        ),
        formulas=(
            "h = D·tan α",
            "V_g = z·π/4·d²·h",
            "α = arctan(4·V_w/(π·d²·z·D))",
            "Q = V_g·n·η_v",
        ),
        assumptions=("Pistons parallel to the shaft that follow a flat plate.",),
        limitations=(
            "Not for bent-axis machines, whose stroke follows from the sine of the angle and the circle of the drive "
            "flange, nor for tilted cylinder bores.",
            "Forces on the plate and the slippers are not checked.",
        ),
        sources=(ESPOSITO_PUMPS, NPTEL_DISPLACEMENT),
        related=("mechanical/F-2001", "mechanical/F-2101", "mechanical/F-2005"),
        formula=_formula,
    )
)
