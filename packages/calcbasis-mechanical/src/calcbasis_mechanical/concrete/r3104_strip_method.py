"""mechanical/R-3104 — Strip method for a rectangular slab (Hillerborg)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-3104"


def _strip(load, reach, span, ratio, fixed):
    """Largest sagging moment of a strip with a load over a reach from both ends. fixed counts its fixed ends."""
    if fixed == 2:
        return load * reach**2 / 2.0 / (1.0 + ratio)
    if fixed == 0:
        return load * reach**2 / 2.0
    # one fixed end: m = R²/(2·p) with R = p·c − i·m/l at the simple end
    low, high = 0.0, load * reach**2 / 2.0
    for _ in range(200):
        m = (low + high) / 2.0
        if (load * reach - ratio * m / span) ** 2 / (2.0 * load) > m:
            low = m
        else:
            high = m
    return (low + high) / 2.0


def _formula(v, ctx):
    short, long, load, ratio = v["short_span"], v["long_span"], v["load"], v["moment_ratio"]
    if short > long * (1.0 + 1e-9):
        raise CalcError("invalid_value", f"{CALC_ID}: short_span is above long_span.", hint="Swap the two.")
    ends = {"both_simple": 0, "one_fixed": 1, "both_fixed": 2}
    across, along = ends[v["long_sides"]], ends[v["short_sides"]]
    c = short / 4.0
    rows = {
        "short_middle": (_strip(load, short / 2.0, short, ratio, across), across),
        "short_edge": (_strip(load / 2.0, c, short, ratio, across), across),
        "long_middle": (_strip(load, c, long, ratio, along), along),
        "long_edge": (_strip(load / 2.0, c, long, ratio, along), along),
    }
    result = {"band": c}
    for name, (moment, fixed) in rows.items():
        result[f"{name}_span"] = moment
        if fixed:
            result[f"{name}_support"] = ratio * moment
    result["short_middle_width"] = long - 2.0 * c
    result["long_middle_width"] = short - 2.0 * c
    if long > 2.0 * short * (1.0 + 1e-9):
        ctx.warn("one_way", "The slab is more than twice as long as wide. Most of it works in one direction only.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Strip method for a rectangular slab (Hillerborg)",
        version="1.0.0",
        summary="Design moments of a rectangular slab with fixed or simple edges by the strip method: bands of a quarter of the short span along the edges, with half of the load in each direction in the corners.",
        keywords=(
            "strip method",
            "Hillerborg",
            "lower bound",
            "slab strips",
            "two-way slab",
            "plastic design",
            "条带法",
            "双向板",
            "下限法",
            "板带弯矩",
            "塑性设计",
        ),
        inputs=(
            positive("short_span", "Short side of the slab.", "m", "l_x"),
            positive("long_span", "Long side of the slab.", "m", "l_y"),
            positive("load", "Design even load.", "kPa", "q"),
            Param(
                "long_sides",
                "The two long sides: both_simple, one_fixed or both_fixed.",
                kind="choice",
                choices=("both_simple", "one_fixed", "both_fixed"),
            ),
            Param(
                "short_sides",
                "The two short sides: both_simple, one_fixed or both_fixed.",
                kind="choice",
                choices=("both_simple", "one_fixed", "both_fixed"),
            ),
            Param(
                "moment_ratio",
                "Moment at a fixed edge over the moment within the span, chosen by the designer.",
                unit="1",
                symbol="i",
                default=2.0,
                default_reason="close to elastic behaviour of a strip with two fixed ends",
                hard_min=0.5,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("short_middle_span", "Short direction, middle strip: moment in the span.", "kN*m/m", "m_x1"),
            Output("short_middle_support", "The same strip: moment at a fixed edge.", "kN*m/m", "m_x1s"),
            Output(
                "short_edge_span",
                "Short direction, strips along the short sides: moment in the span.",
                "kN*m/m",
                "m_x2",
            ),
            Output("short_edge_support", "The same strips: moment at a fixed edge.", "kN*m/m", "m_x2s"),
            Output("long_middle_span", "Long direction, middle strip: moment in the span.", "kN*m/m", "m_y1"),
            Output("long_middle_support", "The same strip: moment at a fixed edge.", "kN*m/m", "m_y1s"),
            Output(
                "long_edge_span", "Long direction, strips along the long sides: moment in the span.", "kN*m/m", "m_y2"
            ),
            Output("long_edge_support", "The same strips: moment at a fixed edge.", "kN*m/m", "m_y2s"),
            Output("band", "Width of the edge bands.", "m", "c"),
            Output("short_middle_width", "Width of the middle strip of the short direction.", "m", "b_x"),
            Output("long_middle_width", "Width of the middle strip of the long direction.", "m", "b_y"),
        ),
        formulas=(
            "c = l_x/4, b_x = l_y − 2·c, b_y = l_x − 2·c",
            "Middle strip of the short direction: load q over the whole span",
            "Edge strips of both directions: load q/2 over the length c at both ends",
            "Middle strip of the long direction: load q over the length c at both ends",
            "Simple ends: m = p·c_l²/2, with c_l = l_x/2 for the first strip and c else; two fixed ends: m = p·c_l²/(2·(1 + i))",
            "One fixed end: m = R²/(2·p), R = p·c_l − i·m/l",
            "m_s = i·m",
        ),
        assumptions=(
            "Each part of the slab gives its load to strips that work like beams. Any such split is safe if the slab can deform enough.",
            "Twisting moments are left out, which is on the safe side for strength.",
        ),
        limitations=(
            "The load split is a choice. It is safe for strength, but it says nothing about cracks and sag. Stay close to elastic moments.",
            "No openings and no free edges. They need strong bands around them.",
            "The bars of each strip are spread evenly over its width.",
            "Even load only.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-3101",
            "mechanical/R-3102",
            "mechanical/R-3103",
            "mechanical/R-3107",
        ),
        formula=_formula,
    )
)
