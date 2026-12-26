"""mechanical/Y-4105 — position error with a drill bushing."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LOCATING

CALC_ID = "mechanical/Y-4105"


def _formula(v, ctx):
    play, guide = v["clearance"], v["guide_length"]
    fixed = (v["jig_tolerance"], v["liner_clearance"] / 2.0, v["bushing_eccentricity"])
    entry = play / 2.0 + play * v["gap"] / guide
    bottom = play / 2.0 + play * (v["gap"] + v["depth"]) / guide
    total = sum(fixed) + bottom
    out = {
        "tilt": math.degrees(math.atan(play / guide)),
        "entry_error": sum(fixed) + entry,
        "bottom_error": total,
        "likely_error": math.sqrt(sum(x**2 for x in fixed) + bottom**2),
    }
    if total > 0.0:
        out["drill_share"] = 100.0 * bottom / total
    if v["allowed_error"] is not None:
        room = v["allowed_error"] - sum(fixed) - play / 2.0
        if room > 0.0:
            out["needed_guide"] = play * (v["gap"] + v["depth"]) / room
        else:
            ctx.warn("guide_cannot_help", "No guide length is enough: reduce the clearances or the jig tolerance.")
        if total > v["allowed_error"]:
            ctx.warn("error_too_large", "The largest error is above the value allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Position error with a drill bushing",
        version="1.0.0",
        summary="Offset and tilt of a drill in a bushing from clearance, guide length and distance to the part, with the largest position error at the entry and at the bottom of the hole.",
        keywords=(
            "drill bushing",
            "drill jig",
            "guide length",
            "hole position error",
            "chip clearance",
            "钻套",
            "钻模",
            "引导长度",
            "孔位误差",
        ),
        inputs=(
            Param(
                "clearance",
                "Largest clearance of the drill in the bushing, on the diameter.",
                unit="mm",
                symbol="X_1",
                hard_min=0.0,
            ),
            Param(
                "guide_length", "Length of the bushing.", unit="mm", symbol="H", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("gap", "Distance from the bushing to the part.", unit="mm", symbol="h", hard_min=0.0),
            Param("depth", "Depth of the hole.", unit="mm", symbol="B", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "jig_tolerance",
                "Tolerance of the bushing position in the jig, plus or minus.",
                unit="mm",
                symbol="δ_L",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "liner_clearance",
                "Largest clearance of a changeable bushing in its liner, on the diameter.",
                unit="mm",
                symbol="X_2",
                required=False,
                default=0.0,
                default_reason="pressed in",
                hard_min=0.0,
            ),
            Param(
                "bushing_eccentricity",
                "Largest offset of the bore of the bushing from its outside.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "allowed_error",
                "Position error allowed at the bottom, plus or minus.",
                unit="mm",
                symbol="δ_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("tilt", "Largest tilt of the drill.", "deg", "θ"),
            Output("entry_error", "Largest error at the entry.", "mm", "δ_1"),
            Output("bottom_error", "Largest error at the bottom.", "mm", "δ_2"),
            Output("likely_error", "Error at the bottom, root of the sum of squares.", "mm", "δ_q"),
            Output(
                "drill_share", "Part of the largest error that comes from the drill in the bushing.", "percent", "q"
            ),
            Output("needed_guide", "Guide length for the error allowed.", "mm", "H_a"),
        ),
        formulas=(
            "tan θ = X_1/H",
            "drill: X_1/2 + X_1·(h + B)/H at the bottom",
            "δ_2 = δ_L + X_2/2 + e + δ_B",
            "H_a = X_1·(h + B)/(δ_a − δ_L − X_2/2 − e − X_1/2)",
        ),
        assumptions=("The drill is straight and rigid and leans against opposite ends of the bushing.",),
        limitations=(
            "A hole on a sloping face or a wrongly ground point pushes the drill further off.",
            "The error of locating the part in the jig comes on top; see mechanical/Y-4102.",
        ),
        sources=(LOCATING,),
        related=(
            "mechanical/Y-4102",
            "mechanical/Y-4103",
            "mechanical/Y-4106",
        ),
        formula=_formula,
    )
)
