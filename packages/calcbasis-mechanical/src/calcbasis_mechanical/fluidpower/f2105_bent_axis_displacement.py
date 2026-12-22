"""mechanical/F-2105 — displacement of a bent-axis pump or motor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._common import DISPLACEMENT_HINT, efficiency, exactly_one
from ._geometry import SPEED_OPTIONAL, delivered
from ._oil import positive

CALC_ID = "mechanical/F-2105"

BENT_AXIS = Source(
    title="CalcBasis derivation: stroke of a piston whose rod runs on a tilted drive flange",
    license_status="own_derivation",
    note="Seen along the cylinder barrel, the ball of the rod moves by D·sin β between its two dead centres.",
)


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("bend_angle", "wanted_displacement"), "The angle gives the displacement, and the other way round."
    )
    area = v["piston_count"] * math.pi * v["piston_diameter"] ** 2 / 4.0
    if given == "bend_angle":
        stroke = v["flange_circle_diameter"] * math.sin(math.radians(v["bend_angle"]))
        angle = v["bend_angle"]
    else:
        stroke = 1000.0 * v["wanted_displacement"] / area
        ratio = stroke / v["flange_circle_diameter"]
        if ratio >= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: no angle gives this displacement with these pistons. No result is returned.",
                hint="Take more or thicker pistons, or a larger flange circle.",
            )
        angle = math.degrees(math.asin(ratio))
    if angle > 45.0:
        ctx.warn(
            "angle_large", f"An angle of {angle:.0f}° is more than bent-axis machines are built for, about 40 to 45°."
        )
    displacement = area * stroke / 1000.0
    return {"displacement": displacement, "angle": angle, "piston_stroke": stroke, **delivered(displacement, v)}


register(
    Calculation(
        id=CALC_ID,
        name="Bent-axis piston pump or motor displacement from its geometry",
        version="1.0.0",
        summary=(
            "Displacement per revolution of a bent-axis pump or motor from number, diameter and circle of the "
            "pistons and the angle between shaft and barrel, or the angle a wanted displacement needs."
        ),
        keywords=(
            "bent axis pump",
            "bent axis motor",
            "piston displacement",
            "bend angle",
            "drive flange",
            "斜轴泵",
            "斜轴马达",
            "斜轴式柱塞泵排量",
            "斜轴倾角",
            "弯轴泵",
        ),
        inputs=(
            Param("piston_count", "Number of pistons.", symbol="z", hard_min=1.0, whole=True),
            positive("piston_diameter", "Diameter of a piston.", "mm", "d"),
            positive(
                "flange_circle_diameter",
                "Circle of the ball joints on the drive flange, not the circle of the cylinder bores.",
                "mm",
                "D_f",
            ),
            Param(
                "bend_angle",
                "Angle between the shaft and the barrel.",
                unit="deg",
                symbol="β",
                required=False,
                hard_min=0.0,
                hard_max=60.0,
            ),
            positive(
                "wanted_displacement",
                f"Displacement wanted, to get the angle. {DISPLACEMENT_HINT}",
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
                "The pistons must fit next to each other.",
                lambda v: (
                    v["piston_count"] < 2
                    or v["flange_circle_diameter"] * math.sin(math.pi / v["piston_count"]) > v["piston_diameter"]
                ),
                hint="Check the number of pistons, their diameter and the circle.",
            ),
        ),
        outputs=(
            Output("displacement", "Geometric displacement per revolution.", "cm**3/rev", "V_g"),
            Output("angle", "Angle between the shaft and the barrel.", "deg", "β"),
            Output("piston_stroke", "Stroke of a piston.", "mm", "h"),
            Output("flow", "Flow at the speed, with the volumetric efficiency.", "L/min", "Q"),
        ),
        formulas=(
            "h = D_f·sin β",
            "V_g = z·π/4·d²·h",
            "β = arcsin[4·V_w/(π·d²·z·D_f)]",
            "Q = V_g·n·η_v",
        ),
        assumptions=(
            ("The barrel turns as fast as the shaft, and the piston rods stay nearly in line with the bores."),
        ),
        limitations=(
            ("For swash-plate machines use mechanical/F-2104: their stroke goes with the tangent of the angle."),
            ("Some makers count the angle between other axes; compare with the data sheet."),
        ),
        sources=(BENT_AXIS,),
        related=(
            "mechanical/F-2104",
            "mechanical/F-2001",
            "mechanical/F-2011",
        ),
        formula=_formula,
    )
)
