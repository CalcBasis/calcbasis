"""mechanical/F-2102 — displacement of gerotor pumps and orbital motors."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import DISPLACEMENT_HINT, efficiency, exactly_one
from ._geometry import SPEED_OPTIONAL, delivered
from ._oil import positive

CALC_ID = "mechanical/F-2102"

CHAMBERS = Source(
    title="CalcBasis derivation: chambers filled per turn of the shaft",
    license_status="own_derivation",
    note="The outer rotor has one tooth more than the inner one. With both rotors turning, z chambers fill per turn of "
    "the inner rotor. With the outer ring held, the inner rotor orbits z times per turn, and every orbit fills z + 1 "
    "chambers.",
)


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("width", "wanted_displacement"), "Width of the rotors, or the wanted displacement."
    )
    z = v["inner_teeth"]
    swept = v["largest_chamber_area"] - v["smallest_chamber_area"]
    if swept <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the largest chamber must be larger than the smallest. No result is returned.",
            hint="Check that the two areas were not swapped.",
        )
    fillings = z if v["rotor_set"] == "gerotor" else z * (z + 1.0)
    if given == "width":
        width = v["width"]
    else:
        width = 1000.0 * v["wanted_displacement"] / (fillings * swept)
    displacement = fillings * swept * width / 1000.0
    return {
        "rotor_width": width,
        "chambers_per_turn": fillings,
        "torque_per_bar": displacement / (20.0 * math.pi),
        **delivered(displacement, v),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gerotor pump and orbital motor displacement",
        version="1.0.0",
        summary=(
            "Displacement per revolution of gerotor pumps and of orbital (geroler) motors from the number of "
            "teeth, the largest and smallest chamber and the width of the rotors, or the width a wanted "
            "displacement needs."
        ),
        keywords=(
            "gerotor pump",
            "internal gear pump displacement",
            "orbital motor",
            "geroler motor",
            "orbit motor displacement",
            "摆线泵",
            "摆线转子泵排量",
            "摆线马达排量",
            "内啮合齿轮泵",
            "转子泵",
        ),
        inputs=(
            Param(
                "rotor_set",
                "gerotor: both rotors turn about fixed axes, the shaft drives the inner one. orbital: the "
                "outer ring stands still and the inner rotor orbits in it, as in low-speed motors.",
                kind="choice",
                choices=("gerotor", "orbital"),
            ),
            Param(
                "inner_teeth",
                "Teeth of the inner rotor; the outer one has one more.",
                symbol="z",
                hard_min=3.0,
                whole=True,
            ),
            positive(
                "largest_chamber_area",
                "Area of the largest chamber between the rotors, from the drawing.",
                "mm**2",
                "A_max",
            ),
            Param(
                "smallest_chamber_area",
                "Area of the smallest chamber.",
                unit="mm**2",
                symbol="A_min",
                required=False,
                default=0.0,
                default_reason="chamber closes fully",
                hard_min=0.0,
            ),
            positive("width", "Width of the rotors.", "mm", "b", required=False),
            positive(
                "wanted_displacement",
                f"Displacement wanted, to get the width. {DISPLACEMENT_HINT}",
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
        outputs=(
            Output("displacement", "Displacement per turn of the shaft.", "cm**3/rev", "V_g"),
            Output("rotor_width", "Width of the rotors.", "mm", "b_r"),
            Output("torque_per_bar", "Torque of a motor per bar, without losses.", "N*m/bar", "T_b"),
            Output("flow", "Flow of a pump at the speed, with the volumetric efficiency.", "L/min", "Q"),
            Output("chambers_per_turn", "Chambers filled per turn of the shaft.", "1", "j", intermediate=True),
        ),
        formulas=(
            "gerotor: j = z; orbital: j = z·(z + 1)",
            "V_g = j·(A_max − A_min)·b_r",
            "b_r = V_w/[j·(A_max − A_min)] or b_r = b",
            "T_b = V_g/(2·π)",
            "Q = V_g·n·η_v",
        ),
        assumptions=(
            ("The outer rotor has one tooth more than the inner one."),
            ("Every chamber fills and empties completely between its largest and smallest area."),
        ),
        limitations=(
            ("Measure the areas in CAD for the two positions; formulas with tip and root circles only come close."),
            ("Crescent pumps with two or more teeth difference are not covered."),
        ),
        sources=(CHAMBERS,),
        related=(
            "mechanical/F-2101",
            "mechanical/F-2106",
            "mechanical/F-2001",
            "mechanical/F-2202",
        ),
        formula=_formula,
    )
)
