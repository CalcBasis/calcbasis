"""mechanical/J-2307 — ties and columns that hold an infill wall in a frame (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, wrong

CALC_ID = "mechanical/J-2307"


def _steps(size: float, step: float) -> int:
    return math.ceil(size / step - 1e-9)


def _formula(v, ctx):
    length, height, thickness, opening = 1000.0 * v["length"], 1000.0 * v["height"], v["thickness"], v["opening_width"]
    edge = v["edge_distance"] or 0.0
    if opening + edge >= length:
        raise wrong(CALC_ID, "the opening does not fit in the wall.", "Check opening_width, edge_distance and length.")
    rows = max(_steps(height, 500.0) - 1, 1)  # no row at the floor and at the beam
    if v["method"] == "joined":
        beams = 0 if height <= 4000.0 else 1 if height <= 6000.0 else _steps(height, 2000.0) - 1
        columns = 1 if length > 5000.0 or length > 2.0 * height else 0
        if columns:
            ctx.warn("tie_the_top", "A wall this long should also be tied to the beam above it.")
        if v["edge_distance"] is not None and opening > 0.0 and edge < 240.0:
            ctx.warn(
                "narrow_edge", "Less than 240 mm of wall beside the opening: use a concrete frame around the opening."
            )
        bars = 3 if thickness > 240.0 else 2
        return {
            "columns": columns,
            "beams": beams,
            "rows": rows,
            "bars_per_row": bars,
            "bar_length": 700.0,
            "bar_area": bars * 9.0 * math.pi / 0.5,
        }
    spacing = min(20.0 * thickness, 4000.0)
    if height > 6000.0:
        ctx.warn("too_high", "A wall apart from the frame should not be higher than 6 m.")
    if opening > 2100.0:
        ctx.warn(
            "wide_opening",
            "Openings wider than 2.1 m need a concrete post of at least 50 mm with one bar at each side.",
        )
    return {
        "columns": _steps(length, spacing) + 1,
        "beams": 1 if height > 4000.0 else 0,
        "rows": rows,
        "top_clips": max(_steps(length, 1500.0) - 1, 1),
        "column_spacing": spacing,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ties and columns that hold an infill wall in a frame (GB 50003)",
        version="1.0.0",
        summary="Number of tie bars, clips, small columns and tie beams that an infill wall in a concrete frame needs, for walls joined to the frame and for walls set apart from it by a gap.",
        keywords=(
            "infill wall ties",
            "tie bars",
            "partition wall anchorage",
            "frame and infill",
            "填充墙",
            "拉结筋",
            "拉结钢筋",
            "构造柱间距",
            "水平系梁",
            "脱开",
            "卡口铁件",
            "masonry",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "method",
                "joined: tie bars run from the columns into the wall. apart: a gap of at least 20 mm around the wall, held by clips.",
                kind="choice",
                choices=("joined", "apart"),
            ),
            Param(
                "length",
                "Length of the wall between the columns of the frame.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("height", "Height of the wall.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "opening_width",
                "Width of the widest opening.",
                unit="mm",
                symbol="b_o",
                required=False,
                default=0.0,
                default_reason="no opening",
                hard_min=0.0,
            ),
            Param(
                "edge_distance",
                "Length of wall between the frame and the opening.",
                unit="mm",
                symbol="a_o",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("columns", "Small columns in the wall, those at its ends included.", "1", "n_c"),
            Output("beams", "Tie beams over the height of the wall, joined to the columns.", "1", "n_b"),
            Output("rows", "Rows of tie bars at each column of the frame, or of clips at each side.", "1", "n_r"),
            Output("bars_per_row", "Tie bars in each row (joined).", "1", "n_1"),
            Output("bar_length", "Least length of the tie bars in the wall (joined).", "mm", "l_t"),
            Output("bar_area", "Area of the tie bars per metre of height (joined).", "mm**2/m", "a_s"),
            Output("top_clips", "Clips along the top (apart).", "1", "n_t"),
            Output("column_spacing", "Largest distance of the small columns (apart).", "mm", "s_c"),
        ),
        formulas=(
            "joined: one row for each 500 mm, 2 bars of 6 mm, 3 for t > 240 mm, 700 mm long",
            "apart: s_c = min(20·t, 4000 mm), n_c = ⌈L/s_c⌉ + 1",
            "n_b = 1 for H > 4 m; joined and H > 6 m: one for each 2 m",
        ),
        assumptions=(
            "Rows of ties and clips start one step above the floor and end one step or less below the beam.",
            "Tie bars of 6 mm.",
        ),
        limitations=(
            SCOPE,
            "Detailing rules, not a check of strength. Check the wall for wind and earthquakes on its own (mechanical/J-2303).",
            "GB/T 50011, 13.3 has more rules for infill walls in earthquake zones, such as longer tie bars.",
            "Cut the tie bars at staggered places at least 200 mm apart (joined).",
            "The columns in the wall (apart): at least 100 mm wide, bars of 10 mm, links of 5 mm at no more than 400 mm, and a gap of 15 mm above them.",
        ),
        sources=(gb50003("6.3.4", "Rules for infill walls apart from the frame (item 1) and joined to it (item 2)."),),
        related=(
            "mechanical/J-1401",
            "mechanical/J-1406",
            "mechanical/J-2303",
        ),
        formula=_formula,
    )
)
