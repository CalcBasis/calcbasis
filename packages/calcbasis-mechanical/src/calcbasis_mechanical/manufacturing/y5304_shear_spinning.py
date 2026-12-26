"""mechanical/Y-5304 — shear spinning: sine law and passes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SINE_LAW, many, scope_error

CALC_ID = "mechanical/Y-5304"


def _formula(v, ctx):
    first, last = math.sin(math.radians(v["start_angle"])), math.sin(math.radians(v["wall_angle"]))
    if last >= first:
        raise scope_error(CALC_ID, "the cone does not get steeper, so the wall does not thin.", "Check both angles.")
    ratio = last / first
    end = v["blank_thickness"] * ratio
    out = {"wall_thickness": end, "reduction": 100.0 * (1.0 - ratio)}
    if v["pass_reduction"] is not None:
        passes = many(CALC_ID, math.log(ratio) / math.log1p(-v["pass_reduction"] / 100.0), "passes")
        step = ratio ** (1.0 / passes)
        out |= {
            "passes": passes,
            "reduction_per_pass": 100.0 * (1.0 - step),
            "first_pass_angle": math.degrees(math.asin(first * step)),
        }
    if v["roller_gap"] is not None:
        error = v["roller_gap"] / end - 1.0
        out["gap_error"] = 100.0 * error
        if error < -0.05:
            ctx.warn(
                "overspun",
                "The gap is well below the sine law: metal piles up in front of the roller and the flange bends.",
            )
        elif error > 0.05:
            ctx.warn("underspun", "The gap is well above the sine law: the flange is pulled in and may wrinkle.")
    if v["large_diameter"] is not None:
        if v["small_diameter"] >= v["large_diameter"]:
            raise scope_error(CALC_ID, "the small end is not smaller than the open end.", "Check the diameters.")
        reach = (v["large_diameter"] - v["small_diameter"]) / 2.0
        out["wall_length"] = reach / last
        out["cone_height"] = reach / math.tan(math.radians(v["wall_angle"]))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear spinning: sine law and passes",
        version="1.0.0",
        summary="Wall thickness of a cone after shear spinning by the sine law, from a flat blank or a cone, the reduction, the wall angles of several passes for a largest reduction, and the error of the roller gap.",
        keywords=(
            "shear spinning",
            "sine law",
            "flow forming",
            "cone",
            "metal spinning",
            "剪切旋压",
            "正弦律",
            "强力旋压",
            "锥形件",
            "减薄率",
        ),
        inputs=(
            Param(
                "blank_thickness",
                "Thickness before spinning.",
                unit="mm",
                symbol="t_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_angle",
                "Angle between the wall of the cone and its axis.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "start_angle",
                "Angle between wall and axis before; 90° for a flat blank.",
                unit="deg",
                symbol="α_0",
                required=False,
                default=90.0,
                default_reason="flat blank",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "pass_reduction",
                "Largest reduction of the thickness in one pass, from tests of the material.",
                unit="percent",
                symbol="r_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "roller_gap",
                "Gap between roller and mandrel.",
                unit="mm",
                symbol="g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "large_diameter",
                "Mean diameter at the open end, for the length of the wall.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "small_diameter",
                "Mean diameter at the small end.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="a full cone",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("wall_thickness", "Thickness of the wall by the sine law.", "mm", "t_1"),
            Output("reduction", "Reduction of the thickness.", "percent", "r"),
            Output("passes", "Passes needed.", "1", "N"),
            Output("reduction_per_pass", "Reduction in each pass when all are equal.", "percent", "r_p"),
            Output("first_pass_angle", "Wall angle after the first pass.", "deg", "α_1"),
            Output("gap_error", "Gap over the sine law thickness, less one.", "percent", "e_g"),
            Output("wall_length", "Length of the wall along its slope.", "mm", "l"),
            Output("cone_height", "Height of the cone.", "mm", "h"),
        ),
        formulas=(
            "t_1 = t_0·sin α/sin α_0",
            "r = 1 − t_1/t_0",
            "N = ceil(ln(t_1/t_0)/ln(1 − r_x))",
            "sin α_1 = sin α_0·(t_1/t_0)^(1/N)",
        ),
        assumptions=("Every point keeps its distance from the axis, so the thickness along the axis stays the same.",),
        limitations=(
            "Not for tubes, where the wall is thinned at constant diameter, and not for conventional spinning, where the thickness is meant to stay.",
            "The largest reduction depends on ductility and on feed and shape of the roller.",
        ),
        sources=(SINE_LAW,),
        related=(
            "mechanical/Y-5301",
            "mechanical/Y-5403",
            "mechanical/Y-5206",
        ),
        formula=_formula,
    )
)
