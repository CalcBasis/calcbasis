"""mechanical/Y-1109 — mean chip thickness with a nose radius."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NOSE

CALC_ID = "mechanical/Y-1109"


def _formula(v, ctx):
    depth, feed, radius, angle = v["depth_of_cut"], v["feed"], v["nose_radius"], math.radians(v["edge_angle"])
    limit = radius * (1.0 - math.cos(angle))
    if depth > limit:
        length, steepest = radius * angle + (depth - limit) / math.sin(angle), angle
    else:
        steepest = 2.0 * math.asin(math.sqrt(depth / (2.0 * radius)))
        length = radius * steepest
    ratio = depth / length
    if feed > radius / 2.0:
        ctx.warn(
            "coarse_feed", "The feed is above half of the nose radius: the marks are deep and this estimate is rough."
        )
    out = {
        "mean_thickness": feed * ratio,
        "largest_thickness": feed * math.sin(steepest),
        "contact_length": length,
        "effective_angle": math.degrees(math.asin(min(1.0, ratio))),
        "round_depth": limit,
    }
    if v["wanted_thickness"] is not None:
        out["feed_for_thickness"] = v["wanted_thickness"] / ratio
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mean chip thickness with a nose radius",
        version="1.0.0",
        summary="Length of the edge in contact, mean and largest chip thickness and the effective entering angle of a turning tool with a nose radius, and the feed for a wanted mean chip thickness.",
        keywords=(
            "nose radius",
            "mean chip thickness",
            "equivalent chip thickness",
            "effective entering angle",
            "edge length in cut",
            "刀尖圆弧",
            "平均切屑厚度",
            "等效主偏角",
            "切削刃接触长度",
        ),
        inputs=(
            Param("depth_of_cut", "Depth of cut.", unit="mm", symbol="a_p", hard_min=0.0, hard_min_exclusive=True),
            Param("feed", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "nose_radius", "Nose radius of the tool.", unit="mm", symbol="r", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "edge_angle",
                "Angle between the main edge and the feed direction.",
                unit="deg",
                symbol="κ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "wanted_thickness",
                "Mean chip thickness wanted, to get the feed.",
                unit="mm",
                symbol="h_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("mean_thickness", "Mean chip thickness.", "mm", "h_m"),
            Output("largest_thickness", "Largest chip thickness.", "mm", "h_x"),
            Output("contact_length", "Length of the edge in contact.", "mm", "l_e"),
            Output("effective_angle", "Entering angle of a straight edge with the same mean thickness.", "deg", "κ_e"),
            Output("round_depth", "Depth up to which only the nose cuts.", "mm", "a_r"),
            Output("feed_for_thickness", "Feed for the thickness wanted.", "mm", "f_w"),
        ),
        formulas=(
            "a_r = r·(1 − cos κ)",
            "l_e = r·κ + (a_p − a_r)/sin κ (a_p > a_r), r·acos(1 − a_p/r) otherwise",
            "h_m = a_p·f/l_e",
            "sin κ_e = h_m/f",
        ),
        assumptions=("The feed is small against the nose radius, so the contact on the minor edge is left out.",),
        limitations=(
            "Depths below about the edge rounding rub instead of cutting.",
            "For edge angles above 90° the main edge does not cut on the way in.",
        ),
        sources=(NOSE,),
        related=(
            "mechanical/Y-1107",
            "mechanical/Y-1201",
            "mechanical/Y-2001",
        ),
        formula=_formula,
    )
)
