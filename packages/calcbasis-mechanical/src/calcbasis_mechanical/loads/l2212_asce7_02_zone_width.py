"""mechanical/L-2212 — width a of edge and corner zones, ASCE 7-02 Figures 6-10 and 6-11."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import FT, asce7_02, warn_edition

CALC_ID = "mechanical/L-2212"


def zone_width(least, height):
    """Note on a in Figures 6-10 and 6-11, m."""
    return max(min(0.1 * least, 0.4 * height), 0.04 * least, 3.0 * FT)


def _formula(v, ctx):
    warn_edition(ctx)
    least, h = min(v["length"], v["width"]), v["height"]
    a = zone_width(least, h)
    limit = 60.0 * FT
    low_rise = h <= limit * (1.0 + 1e-9) and h <= least * (1.0 + 1e-9)
    if h > limit * (1.0 + 1e-9):
        ctx.warn(
            "tall_building", "The mean roof height exceeds 60 ft (18.3 m): Figure 6-17 applies and has its own zones."
        )
    elif not low_rise:
        ctx.warn(
            "not_low_rise",
            "The height exceeds the least plan dimension: the low-rise method for the main frame does not apply.",
        )
    return {
        "zone_width": a,
        "end_zone_width": 2.0 * a,
        "tenth_of_width": 0.1 * least,
        "height_part": 0.4 * h,
        "lower_limit": max(0.04 * least, 3.0 * FT),
        "low_rise": 1.0 if low_rise else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Width a of wind edge and corner zones (ASCE 7-02)",
        version="1.0.0",
        summary="Width a of the edge and corner zones of walls and roofs of low buildings for components and cladding, and the end zone 2a of the low-rise main frame method, to ASCE 7-02.",
        keywords=(
            "ASCE 7-02",
            "edge zone width a",
            "corner zone",
            "end zone 2a",
            "components and cladding zones",
            "low-rise building",
            "美标风荷载",
            "边角分区宽度",
            "围护分区",
            "低矮建筑",
        ),
        inputs=(
            Param(
                "length", "Plan length of the building.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("width", "Plan width of the building.", unit="m", symbol="B", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "height",
                "Mean roof height; eave height for slopes up to 10 degrees.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("zone_width", "Width of the edge zone.", "m", "a"),
            Output("end_zone_width", "Width of the end zone of the low-rise main frame method.", "m", "2a"),
            Output("tenth_of_width", "10 percent of the least horizontal dimension.", "m", "0.1 b"),
            Output("height_part", "0.4 times the height.", "m", "0.4 h"),
            Output("lower_limit", "Lower limit of a.", "m", "a_min"),
            Output("low_rise", "1 for a low-rise building by 6.2, otherwise 0.", "1", "low"),
        ),
        formulas=(
            "a = min(0.1 b, 0.4 h), b = min(L, B)",
            "a ≥ max(0.04 b, 3 ft)",
            "low-rise: h ≤ 60 ft and h ≤ b",
        ),
        assumptions=("The plan is a rectangle.",),
        limitations=(
            "The zones of buildings above 60 ft (Figure 6-17), hip, stepped, multispan and sawtooth roofs have further rules in their figures.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.2, Figures 6-10 and 6-11", "Definition of a in the notes of the figures and of a low-rise building."
            ),
        ),
        related=(
            "mechanical/L-2201",
            "mechanical/L-2101",
        ),
        formula=_formula,
    )
)
