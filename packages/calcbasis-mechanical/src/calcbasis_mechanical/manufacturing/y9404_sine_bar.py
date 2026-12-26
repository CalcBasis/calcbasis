"""mechanical/Y-9404 — sine bar and gauge blocks."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GEOMETRY, need, one_of, scope_error

CALC_ID = "mechanical/Y-9404"


SECONDS = math.degrees(1.0) * 3600.0


def _formula(v, ctx):
    length = v["bar_length"]
    if one_of(CALC_ID, v, ("angle", "block_height")) == "angle":
        angle = math.radians(v["angle"])
        height = length * math.sin(angle)
    else:
        height = v["block_height"]
        if height > length * math.sin(math.radians(60.0)) * (1.0 + 1e-12):
            raise scope_error(CALC_ID, "the angle would be above 60°.", "Measure the complementary angle.")
        angle = math.asin(height / length)
    slope = 0.001 / (length * math.cos(angle)) * SECONDS
    if angle > math.radians(45.0) * (1.0 + 1e-12):
        ctx.warn("steep_angle", "Above 45° the error grows quickly: set the complementary angle.")
    out = {
        "height": height,
        "set_angle": math.degrees(angle),
        "sensitivity": slope,
        "angle_error": slope * (v["height_error"] + v["length_error"] * math.sin(angle)),
    }
    if v["indicator_difference"] is not None or v["indicator_distance"] is not None:
        need(CALC_ID, v, ("indicator_difference", "indicator_distance"), "a part angle")
        tilt = math.atan(v["indicator_difference"] / 1000.0 / v["indicator_distance"])
        out["part_angle"] = math.degrees(angle - tilt)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sine bar and gauge blocks",
        version="1.0.0",
        summary="Height of the gauge blocks for an angle on a sine bar, or the angle from the height, with the error of the angle and the reading from a slope over the surface.",
        keywords=(
            "sine bar",
            "gauge blocks",
            "angle measurement",
            "sine table",
            "正弦规",
            "量块",
            "角度测量",
            "垫块高度",
        ),
        inputs=(
            Param(
                "bar_length",
                "Distance between the rollers.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("angle", "Angle wanted.", unit="deg", symbol="α", required=False, hard_min=0.0, hard_max=60.0),
            Param(
                "block_height",
                "Difference of height under the rollers.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "height_error",
                "Error of the height with the blocks.",
                unit="um",
                symbol="δ_h",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "length_error",
                "Error of the roller distance.",
                unit="um",
                symbol="δ_L",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "indicator_difference",
                "Difference of the indicator over the part, far end minus near end.",
                unit="um",
                symbol="Δ_m",
                required=False,
            ),
            Param(
                "indicator_distance",
                "Distance between the two readings.",
                unit="mm",
                symbol="l_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("height", "Height of the blocks.", "mm", "h_b"),
            Output("set_angle", "Angle of the bar.", "deg", "α_b"),
            Output("angle_error", "Greatest error of the angle.", "arcsecond", "δ_α"),
            Output("sensitivity", "Change of the angle per micrometre of height.", "arcsecond/um", "e"),
            Output("part_angle", "Angle of the part from the indicator readings.", "deg", "α_p"),
        ),
        formulas=(
            "h_b = L·sin α",
            "δ_α = (δ_h + δ_L·sin α)/(L·cos α)",
            "α_p = α_b − atan(Δ_m/l_m)",
        ),
        assumptions=(
            "Both rollers have the same diameter and lie on blocks on a flat plate.",
            "The part lies with its thin end at the raised roller side turned so that its top is nearly level.",
        ),
        limitations=(
            "The part must be clamped against sliding along the bar without a twist.",
            "Errors of plate, rollers and wringing belong in the error of the height.",
        ),
        sources=(GEOMETRY,),
        related=(
            "mechanical/Y-9405",
            "mechanical/Y-9403",
        ),
        formula=_formula,
    )
)
