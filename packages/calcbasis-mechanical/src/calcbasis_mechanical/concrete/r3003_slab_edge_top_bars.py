"""mechanical/R-3003 — Top bars at the edge of a slab (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-3003"


def _formula(v, ctx):
    d = v["bar_diameter"]
    least = max(v["bottom_steel"] / 3.0, 1000.0 * math.pi * 8.0**2 / 4.0 / 200.0)
    if v["main_steel"] is not None:
        if v["support"] == "masonry":
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: main_steel counts only beside a concrete beam or wall.",
                hint="Leave it out for a masonry wall.",
            )
        least = max(least, v["main_steel"] / 3.0)
    area = 1000.0 * math.pi * d * d / 4.0
    if d < 8.0:
        ctx.warn("bars_too_thin", "The code asks for a diameter of 8 mm or more.")
    span = v["span"] * 1000.0
    result = {
        "top_steel": least,
        "spacing": min(area / least, 200.0),
        "bar_length": span / (4.0 if v["support"] == "concrete" else 7.0),
    }
    if v["given_spacing"] is not None:
        given = area / v["given_spacing"]
        result.update({"given_steel": given, "utilization": 100.0 * least / given})
        if given < least * (1.0 - 1e-9):
            ctx.warn("too_little_steel", "The top bars are too few.")
        if v["given_spacing"] > 200.0 * (1.0 + 1e-9):
            ctx.warn("bars_too_far_apart", "The top bars are more than 200 mm apart.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Top bars at the edge of a slab (GB/T 50010)",
        version="1.0.0",
        summary="Top bars that a concrete slab needs along edges that were designed as free to turn, and how far they reach into the slab, to GB/T 50010, 9.1.6.",
        keywords=(
            "slab edge",
            "top bars",
            "negative moment",
            "simple support",
            "constructive reinforcement",
            "GB 50010",
            "板面构造钢筋",
            "板边负筋",
            "支座构造筋",
            "嵌固",
            "伸入板内长度",
        ),
        inputs=(
            Param(
                "support",
                "concrete: a beam or wall that is cast with the slab. masonry: the slab is built into a masonry wall.",
                kind="choice",
                choices=("concrete", "masonry"),
            ),
            positive(
                "span",
                "Span of the slab: the main direction of a one-way slab, the shorter side of a two-way slab.",
                "m",
                "l_0",
            ),
            not_negative(
                "bottom_steel",
                "Bottom bars in the middle of the slab in the direction of the top bars.",
                "mm**2/m",
                "a_sb",
            ),
            not_negative(
                "main_steel",
                "Bottom bars of the main direction, if the top bars lie across the main direction of a one-way slab.",
                "mm**2/m",
                "a_sm",
                False,
            ),
            positive("bar_diameter", "Diameter of the top bars.", "mm", "d"),
            positive("given_spacing", "Spacing of the top bars, for a check.", "mm", "s_g", False),
        ),
        outputs=(
            Output("top_steel", "Least top bars per metre.", "mm**2/m", "a_st"),
            Output("spacing", "Largest spacing of the chosen bars.", "mm", "s"),
            Output("bar_length", "Least length of the bars into the slab, from the face of the support.", "mm", "l_e"),
            Output("given_steel", "Top bars with the given spacing.", "mm**2/m", "a_sg"),
            Output("utilization", "Least bars over the given bars.", "percent", "η"),
        ),
        formulas=(
            "a_st = max(a_sb/3, a_sm/3, 251 mm²/m)",
            "251 mm²/m = bars of 8 mm every 200 mm",
            "s = (π·d²/4)/a_st ≤ 200 mm",
            "l_e = l_0/4 beside concrete, l_0/7 in a masonry wall",
            "a_sg = (π·d²/4)/s_g, η = a_st/a_sg",
        ),
        assumptions=(
            "The slab was designed as free to turn at this edge. The support still holds it a little, and cracks would open at the top.",
        ),
        limitations=(
            SCOPE,
            "Corners of the slab need extra bars in two directions or across the corner.",
            "The bars need a full anchorage in the beam, wall or column.",
            "If the edge was designed as fixed, use the bars from its moment instead.",
        ),
        sources=(gb50010("9.1.6", "Top bars at edges without a designed moment."),),
        related=(
            "mechanical/R-3001",
            "mechanical/R-3002",
            "mechanical/R-3508",
        ),
        formula=_formula,
    )
)
