"""mechanical/Y-5207 — clearance and radii of a drawing die."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SJTU_DRAW, scope_error

CALC_ID = "mechanical/Y-5207"


def _formula(v, ctx):
    thick, clearance = v["thickness"], v["clearance_factor"] * v["thickness"]
    if v["size_given"] == "inside":
        punch = v["cup_diameter"]
        die = punch + 2.0 * clearance
    else:
        die = v["cup_diameter"]
        punch = die - 2.0 * clearance
        if punch <= 0.0:
            raise scope_error(CALC_ID, "the cup is narrower than its two walls.", "Check the diameter.")
    if v["clearance_factor"] > 1.2:
        ctx.warn("wide_clearance", "The clearance is above 1.2 times the thickness: the wall becomes wavy.")
    radius = v["die_radius_factor"] * thick
    if not 5.0 <= v["die_radius_factor"] <= 10.0:
        ctx.warn(
            "unusual_radius", "The die radius is outside 5 to 10 times the thickness: small tears, large wrinkles."
        )
    return {
        "clearance": clearance,
        "punch_diameter": punch,
        "die_diameter": die,
        "die_radius": radius,
        "die_radius_min": 5.0 * thick,
        "die_radius_max": 10.0 * thick,
        "punch_radius_min": 0.7 * radius,
        "punch_radius_max": radius,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Clearance and radii of a drawing die",
        version="1.0.0",
        summary="Range of the clearance per side, of the die radius and of the punch radius for deep drawing, and the diameters of punch and die for a cup with a given inside or outside size.",
        keywords=(
            "draw die clearance",
            "die radius",
            "punch radius",
            "deep drawing tool",
            "拉深模间隙",
            "凹模圆角",
            "凸模圆角",
            "拉深模",
        ),
        inputs=(
            Param(
                "thickness",
                "Greatest thickness of the sheet, with its plus tolerance.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("size_given", "Which size of the cup must be right.", kind="choice", choices=("inside", "outside")),
            Param(
                "cup_diameter",
                "That diameter of the cup.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clearance_factor",
                "Clearance per side over thickness.",
                symbol="c_z",
                required=False,
                default=1.1,
                default_reason="middle of 1.0 to 1.2",
                hard_max=1.5,
                hard_min=1.0,
            ),
            Param(
                "die_radius_factor",
                "Die radius over thickness.",
                symbol="c_d",
                required=False,
                default=8.0,
                default_reason="within 5 to 10",
                hard_max=20.0,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("clearance", "Clearance per side.", "mm", "z"),
            Output("punch_diameter", "Diameter of the punch.", "mm", "D_p"),
            Output("die_diameter", "Diameter of the die.", "mm", "D_d"),
            Output("die_radius", "Radius of the die edge.", "mm", "R_d"),
            Output("die_radius_min", "Smallest advisable die radius.", "mm", "R_d,min"),
            Output("die_radius_max", "Largest advisable die radius.", "mm", "R_d,max"),
            Output("punch_radius_min", "Smallest advisable punch radius.", "mm", "R_p,min"),
            Output("punch_radius_max", "Largest advisable punch radius.", "mm", "R_p,max"),
        ),
        formulas=(
            "z = c_z·t, c_z = 1.0 to 1.2",
            "D_d = D_p + 2·z",
            "R_d = c_d·t, c_d = 5 to 10",
            "R_p = 0.7·R_d to R_d",
        ),
        assumptions=(
            "Steel sheet, first draw of a round cup.",
            "An inside size is made by the punch, an outside size by the die.",
        ),
        limitations=(
            "Tolerances and wear of the tools are not included.",
            "In later draws and for the finished radius of the cup the radii are smaller.",
        ),
        sources=(SJTU_DRAW,),
        related=(
            "mechanical/Y-5203",
            "mechanical/Y-5204",
            "mechanical/Y-5206",
            "mechanical/Y-5005",
        ),
        formula=_formula,
    )
)
