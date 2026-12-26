"""mechanical/Y-5202 — blank of a drawn rectangular box."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import AREA, scope_error

CALC_ID = "mechanical/Y-5202"


def _formula(v, ctx):
    a, b, corner, bottom = v["length"], v["width"], v["corner_radius"], v["bottom_radius"]
    rise = v["height"] + v["trim"] - bottom
    if 2.0 * corner > min(a, b) * (1.0 + 1e-12) or bottom > corner * (1.0 + 1e-12) or rise < 0.0:
        raise scope_error(
            CALC_ID,
            "the radii do not fit into the box.",
            "r_c is at most half the width; r_b at most r_c and the height.",
        )
    wall = rise + 0.5 * math.pi * bottom
    flat = corner - bottom
    square = flat**2 + 2.0 * bottom * (0.5 * math.pi * flat + bottom) + 2.0 * corner * rise
    straight = 2.0 * (a - 2.0 * corner) + 2.0 * (b - 2.0 * corner)
    base = (a - 2.0 * corner) * (b - 2.0 * corner) + straight * flat
    out = {
        "blank_length": a - 2.0 * bottom + 2.0 * wall,
        "blank_width": b - 2.0 * bottom + 2.0 * wall,
        "wall_length": wall,
        "corner_blank_radius": math.sqrt(square),
        "corner_ratio": math.sqrt(square) / corner,
        "box_area": (base + straight * wall + math.pi * square) / 100.0,
    }
    if v["draw_limit"] is not None and out["corner_ratio"] > v["draw_limit"] * (1.0 + 1e-9):
        ctx.warn("corner_too_deep", "The corner needs more than one draw, or a larger corner radius.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Blank of a drawn rectangular box",
        version="1.0.0",
        summary="Length and width of the blank of a drawn rectangular box, the blank radius at the corners from equal area, and the draw ratio of the corners.",
        keywords=(
            "rectangular box",
            "blank development",
            "corner radius",
            "box drawing",
            "矩形盒",
            "拉深毛坯",
            "盒形件",
            "角部毛坯半径",
        ),
        inputs=(
            Param(
                "length",
                "Length of the box over the middle of the walls.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the box over the middle of the walls.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height from the middle of the bottom sheet to the rim.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "corner_radius",
                "Radius of the upright corners, to the middle of the wall.",
                unit="mm",
                symbol="r_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bottom_radius",
                "Radius between bottom and wall, to the middle of the sheet.",
                unit="mm",
                symbol="r_b",
                hard_min=0.0,
            ),
            Param(
                "trim",
                "Allowance for trimming, added to the height.",
                unit="mm",
                symbol="c",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "draw_limit",
                "Largest draw ratio of the corner in one draw.",
                symbol="β_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("blank_length", "Length of the blank.", "mm", "A"),
            Output("blank_width", "Width of the blank.", "mm", "B"),
            Output("wall_length", "Developed length of a straight wall, from the flat bottom.", "mm", "l"),
            Output("corner_blank_radius", "Radius of the blank about the centre of the corner.", "mm", "R"),
            Output("corner_ratio", "Draw ratio of the corner, R over r_c.", "1", "β"),
            Output("box_area", "Surface of the box, which the blank must have.", "cm**2", "S"),
        ),
        formulas=(
            "l = h + c − r_b + π·r_b/2",
            "A = a − 2·r_b + 2·l, B = b − 2·r_b + 2·l",
            "R² = (r_c − r_b)² + 2·r_b·((r_c − r_b)·π/2 + r_b) + 2·r_c·(h + c − r_b)",
        ),
        assumptions=(
            "The sheet keeps its thickness.",
            "Straight walls are folded, and each corner is a quarter of a round cup.",
        ),
        limitations=(
            "The step between the straight edge and the corner arc must be blended by hand, and a trial draw gives the final contour.",
            "Metal flows from the corners into the walls, so the corner draws easier than a round cup of the same ratio.",
        ),
        sources=(AREA,),
        related=(
            "mechanical/Y-5201",
            "mechanical/Y-5203",
            "mechanical/Y-5204",
        ),
        formula=_formula,
    )
)
