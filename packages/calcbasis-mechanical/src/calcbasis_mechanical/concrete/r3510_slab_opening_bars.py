"""mechanical/R-3510 — Bars around an opening in a slab."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    gb50010,
    need_together,
    statics,
)

CALC_ID = "mechanical/R-3510"


def _formula(v, ctx):
    grade, steel, d = v["concrete"], v["steel"], v["bar_diameter"]
    fy, ft = STEEL[steel][1], CONCRETE[grade][1]
    long, across = v["opening_length"], v["opening_width"]
    ratio = v["old_strength"] / fy
    main = v["main_bars"] * across / 1e3 * ratio
    second = v["cross_bars"] * long / 1e3 * ratio
    bar = math.pi * d**2 / 4.0
    shape = 0.16 if steel == "HPB300" else 0.14
    anchor = max(shape * fy / min(ft, CONCRETE["C60"][1]) * d * (1.1 if d > 25.0 and steel != "HPB300" else 1.0), 200.0)
    first = max(math.ceil(main / 2.0 / bar * (1.0 - 1e-9)), 2)
    other = max(math.ceil(second / 2.0 / bar * (1.0 - 1e-9)), 2)
    result = {
        "main_side_steel": main / 2.0,
        "main_side_count": float(first),
        "cross_side_steel": second / 2.0,
        "cross_side_count": float(other),
        "anchorage": anchor,
        "main_bar_length": long + 2.0 * anchor,
        "cross_bar_length": across + 2.0 * anchor,
        "cut_main": main,
        "cut_cross": second,
    }
    if need_together(
        CALC_ID,
        "All three belong to the check of the strips.",
        load=v["load"],
        span=v["span"],
        strip_width=v["strip_width"],
    ):
        span, strip = v["span"], v["strip_width"] / 1e3
        if long / 1e3 > span:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the opening is longer than the span.",
                hint="opening_length runs along the span.",
            )
        plain = v["load"] * strip * span**2 / 8.0
        run = (span - long / 1e3) / 2.0
        extra = v["load"] * across / 2e3 * run**2 / 2.0
        result |= {"strip_moment": plain + extra, "strip_growth": 100.0 * extra / plain}
        if extra > plain:
            ctx.warn(
                "strip_too_narrow",
                "The strip beside the opening gets more load from the cut slab than from its own area. Use beams around the opening.",
            )
    if max(long, across) > 1000.0:
        ctx.warn(
            "large_opening",
            "The opening is larger than 1 m. Designers then often put beams around it. Work out the slab with the opening.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bars around an opening in a slab",
        version="1.0.0",
        summary="Extra bars beside a rectangular opening in a one-way or two-way slab, from the bars that the opening cuts and from the load that the strips beside it take over.",
        keywords=(
            "slab opening",
            "trimmer bars",
            "floor opening",
            "extra bars",
            "cut bars",
            "板开洞",
            "洞口补强钢筋",
            "洞边加筋",
            "楼板洞口",
        ),
        inputs=(
            positive("opening_length", "Size of the opening along the main bars.", "mm", "a_o"),
            positive("opening_width", "Size of the opening across the main bars.", "mm", "b_o"),
            positive("main_bars", "Main bars of the slab in one face.", "mm**2/m", "a_1"),
            zero(
                "cross_bars", "Bars of the slab in the other direction in the same face.", "mm**2/m", "a_2", "left out"
            ),
            positive("bar_diameter", "Diameter of the extra bars.", "mm", "d"),
            CONCRETE_GRADE,
            BARS,
            Param(
                "old_strength",
                "Design strength of the bars that are cut.",
                unit="MPa",
                symbol="f_y1",
                default=360.0,
                default_reason="HRB400",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "load", "Design load of the slab, for a check of the strips beside the opening.", "kPa", "p", False
            ),
            positive("span", "Span of the slab along the main bars.", "m", "l", False),
            positive(
                "strip_width", "Width of the strip on one side that shall take over the load.", "mm", "b_s", False
            ),
        ),
        outputs=(
            Output("main_side_steel", "Extra bars on each side of the opening, along the main bars.", "mm**2", "A_1"),
            Output("main_side_count", "Number of these bars on each side, at least 2.", "1", "n_1"),
            Output("cross_side_steel", "Extra bars on each of the two other sides.", "mm**2", "A_2"),
            Output("cross_side_count", "Number of these bars on each side, at least 2.", "1", "n_2"),
            Output("anchorage", "Length of the bars beyond the edge of the opening.", "mm", "l_a"),
            Output("main_bar_length", "Length of the extra bars along the main bars.", "mm", "L_1"),
            Output("cross_bar_length", "Length of the extra bars in the other direction.", "mm", "L_2"),
            Output("cut_main", "Area of main bars that the opening cuts, in steel of the extra bars.", "mm**2", "A_c1"),
            Output("cut_cross", "The same for the other direction.", "mm**2", "A_c2"),
            Output("strip_moment", "Moment of the strip beside the opening, for a simple span.", "kN*m", "M_s"),
            Output("strip_growth", "Part of it that comes from the cut slab, over its own moment.", "percent", "ΔM"),
        ),
        formulas=(
            "A_c1 = a_1·b_o·f_y1/f_y, A_c2 = a_2·a_o·f_y1/f_y",
            "A_1 = A_c1/2, A_2 = A_c2/2",
            "n = ⌈A/(π·d²/4)⌉ ≥ 2",
            "l_a = α_b·f_y/f_t·d ≥ 200 mm, α_b = 0.14 (ribbed), 0.16 (plain)",
            "L_1 = a_o + 2·l_a, L_2 = b_o + 2·l_a",
            "M_s = p·b_s·l²/8 + p·(b_o/2)·((l - a_o)/2)²/2, ΔM = the second part over the first",
        ),
        assumptions=(
            "The pull of the cut bars moves to the two sides of the opening, half to each.",
            "The opening lies in the middle of the span. The cut slab spans from the support to the edge of the opening, and half of its load there goes to the strips beside the opening.",
        ),
        limitations=(
            SCOPE,
            "Replacing cut bars is common practice, not a rule of GB/T 50010. The least number of 2 bars is a choice of this page.",
            "Do the calculation for each face of the slab.",
            "Openings near a column also weaken it in punching (R-3301).",
            "An opening of a size that lets the bars pass around it needs no extra bars.",
        ),
        sources=(
            statics,
            gb50010("8.3.1", "Anchorage length."),
        ),
        related=(
            "mechanical/R-3002",
            "mechanical/R-3301",
            "mechanical/R-6603",
        ),
        formula=_formula,
    )
)
