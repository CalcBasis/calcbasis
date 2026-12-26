"""mechanical/Y-9405 — tapers and dovetails measured with pins and balls."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GEOMETRY, need, one_of, reject_unused, scope_error

CALC_ID = "mechanical/Y-9405"


FIELDS = {
    "outer_taper": ("pin_diameter", "lower_reading", "upper_reading", "block_height"),
    "taper_hole": ("small_ball", "large_ball", "small_depth", "large_depth"),
    "outer_dovetail": ("pin_diameter", "dovetail_angle"),
    "inner_dovetail": ("pin_diameter", "dovetail_angle"),
}
SIZES = ("corner_width", "pin_reading")


def _taper(half: float, diameter: float) -> dict[str, float]:
    if diameter <= 0.0:
        raise scope_error(CALC_ID, "the diameter comes out below zero.", "Check the readings.")
    return {
        "half_angle": math.degrees(half),
        "full_angle": 2.0 * math.degrees(half),
        "taper_ratio": 2.0 * math.tan(half),
        "diameter": diameter,
    }


def _formula(v, ctx):
    shape = v["shape"]
    used = FIELDS[shape]
    need(CALC_ID, v, used, f"the shape {shape}")
    allowed = used + (SIZES if shape.endswith("dovetail") else ())
    others = {n for names in FIELDS.values() for n in names} | set(SIZES)
    reject_unused(CALC_ID, v, tuple(sorted(others - set(allowed))), f"the shape {shape}")
    if shape == "outer_taper":
        rise = 0.5 * (v["upper_reading"] - v["lower_reading"]) / v["block_height"]
        if rise <= 0.0:
            raise scope_error(CALC_ID, "the upper reading is not larger.", "Stand the taper on its small end.")
        half = math.atan(rise)
        # rollers on the plate touch the flank: centre at d/2 above it
        return _taper(half, v["lower_reading"] - v["pin_diameter"] * (1.0 + 1.0 / math.cos(half) + rise))
    if shape == "taper_hole":
        r1, r2 = 0.5 * v["small_ball"], 0.5 * v["large_ball"]
        distance = v["small_depth"] + r1 - v["large_depth"] - r2
        if r2 <= r1 or distance <= r2 - r1:
            raise scope_error(CALC_ID, "the balls do not both touch the taper.", "The small ball must sit deeper.")
        half = math.asin((r2 - r1) / distance)
        if v["large_depth"] + r2 * (1.0 + math.sin(half)) < 0.0:
            raise scope_error(CALC_ID, "the large ball touches outside the hole.", "Take a smaller ball.")
        return _taper(half, 2.0 * (r2 / math.cos(half) + (v["large_depth"] + r2) * math.tan(half)))
    extra = v["pin_diameter"] * (1.0 + 1.0 / math.tan(math.radians(0.5 * v["dovetail_angle"])))
    sign = 1.0 if shape == "outer_dovetail" else -1.0
    if one_of(CALC_ID, v, SIZES) == "corner_width":
        width = v["corner_width"]
        reading = width + sign * extra
    else:
        reading = v["pin_reading"]
        width = reading - sign * extra
    if min(width, reading) <= 0.0:
        raise scope_error(CALC_ID, "the pins do not fit.", "Take thinner pins or check the width.")
    return {"reading": reading, "width": width}


register(
    Calculation(
        id=CALC_ID,
        name="Tapers and dovetails measured with pins and balls",
        version="1.0.0",
        summary="Taper angle and small diameter from rollers at two heights, angle and mouth of a taper hole from two balls, and the size over or between pins of a dovetail.",
        keywords=(
            "measurement over pins",
            "dovetail",
            "taper measurement",
            "ball gauge",
            "圆柱测量",
            "燕尾槽",
            "锥度测量",
            "钢球测量",
            "量棒",
        ),
        inputs=(
            Param(
                "shape",
                "Outer taper with rollers, taper hole with two balls, outer or inner dovetail with pins.",
                kind="choice",
                choices=("outer_taper", "taper_hole", "outer_dovetail", "inner_dovetail"),
            ),
            Param(
                "pin_diameter",
                "Diameter of the rollers or pins.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lower_reading",
                "Size over the rollers at the small end.",
                unit="mm",
                symbol="M_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upper_reading",
                "Size over the rollers higher up.",
                unit="mm",
                symbol="M_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "block_height",
                "Difference of height between both readings.",
                unit="mm",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "small_ball",
                "Diameter of the small ball.",
                unit="mm",
                symbol="d_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "large_ball",
                "Diameter of the large ball.",
                unit="mm",
                symbol="d_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "small_depth",
                "Depth from the face to the top of the small ball.",
                unit="mm",
                symbol="h_1",
                required=False,
            ),
            Param(
                "large_depth",
                "Depth from the face to the top of the large ball; negative when it stands out.",
                unit="mm",
                symbol="h_2",
                required=False,
            ),
            Param(
                "dovetail_angle",
                "Angle between base and flank.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=89.0,
            ),
            Param(
                "corner_width",
                "Width at the sharp corners between base and flanks.",
                unit="mm",
                symbol="W",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pin_reading",
                "Size over (outer) or between (inner) the pins, to get the width.",
                unit="mm",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("half_angle", "Half of the taper angle.", "deg", "α_h"),
            Output("full_angle", "Taper angle.", "deg", "α"),
            Output("taper_ratio", "Change of diameter per length.", "1", "C"),
            Output("diameter", "Small diameter of the outer taper at the plate, or mouth of the hole.", "mm", "D"),
            Output("reading", "Size over or between the pins of the dovetail.", "mm", "M_p"),
            Output("width", "Width of the dovetail at the sharp corners.", "mm", "W_c"),
        ),
        formulas=(
            "tan α_h = (M_2 − M_1)/(2·H), D = M_1 − d·(1 + 1/cos α_h + tan α_h) (outer taper)",
            "sin α_h = (d_2 − d_1)/(2·(h_1 + d_1/2 − h_2 − d_2/2)) (taper hole)",
            "D = d_2/cos α_h + 2·(h_2 + d_2/2)·tan α_h (taper hole)",
            "M_p = W ± d·(1 + cot(θ/2)) (dovetail)",
        ),
        assumptions=(
            "The outer taper stands on its small end on a flat plate; both rollers touch the plate, then blocks of one height.",
            "Dovetail pins touch base and flank in the sharp corner on each side.",
        ),
        limitations=(
            "Pins must touch the flank below its upper edge; this is not checked.",
            "The width is that of the sharp corner; a relief or radius there does not matter as long as the pins clear it.",
            "Pressing with force flattens balls and pins by some micrometres.",
        ),
        sources=(GEOMETRY,),
        related=(
            "mechanical/Y-9404",
            "mechanical/Y-9406",
        ),
        formula=_formula,
    )
)
