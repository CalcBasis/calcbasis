"""mechanical/X-2010 — minimum reflux ratio from equilibrium data with a tangent pinch."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, fraction, inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2010"


PINCH = own(
    "Operating lines that just touch the equilibrium curve",
    "With straight lines between the points the first contact is at a point of the table or at the line of the feed.",
)


def _curve(points, x):
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def _formula(v, ctx):
    points = [(row["liquid"], row["vapor"]) for row in v["equilibrium"]]
    if any(b[0] <= a[0] or b[1] < a[1] for a, b in zip(points, points[1:], strict=False)):
        raise value_error(CALC_ID, "the liquid must rise from row to row and the vapour must not fall.", "Sort it.")
    z, q, top, bottom = v["feed_fraction"], v["feed_quality"], v["top_fraction"], v["bottom_fraction"]
    if not bottom < z < top:
        raise value_error(CALC_ID, "the feed must lie between bottoms and distillate.", "Check the compositions.")
    if points[0][0] > bottom or points[-1][0] < top:
        raise scope_error(CALC_ID, "the table does not reach from the bottoms to the distillate.", "Add points.")
    inside = [(bottom, _curve(points, bottom)), *(p for p in points if bottom < p[0] < top), (top, _curve(points, top))]
    if any(y <= x for x, y in inside):
        raise scope_error(
            CALC_ID,
            "the curve meets the diagonal between bottoms and distillate.",
            "Stay on one side of the azeotrope.",
        )
    # line of the feed on the curve
    x_feed = bisect(lambda x: q * x + (1.0 - q) * _curve(points, x) - z, bottom, top, 100)
    y_feed = _curve(points, x_feed)
    if y_feed >= top:
        raise scope_error(CALC_ID, "a single flash reaches this distillate.", "No column is needed.")
    at_feed = (top - y_feed) / (y_feed - x_feed)

    def contact(reflux):
        """Largest height of an operating line over the curve, and where."""
        joint = (z * (reflux + 1.0) - (1.0 - q) * top) / ((1.0 - q) * reflux + q * (reflux + 1.0))
        height = (reflux * joint + top) / (reflux + 1.0)
        if joint <= bottom:
            return math.inf, x_feed, y_feed
        worst = (height - _curve(points, joint), joint, _curve(points, joint))
        for x, y in inside[:-1]:
            if x > joint:
                line = (reflux * x + top) / (reflux + 1.0)
            else:
                line = bottom + (height - bottom) * (x - bottom) / (joint - bottom)
            worst = max(worst, (line - y, x, y))
        return worst

    if contact(1e7)[0] >= 0.0:
        raise scope_error(CALC_ID, "even a very large reflux does not make this separation.", "Check the table.")
    least = bisect(lambda r: -contact(r)[0], 0.0, 1e7, 120)
    _, x_touch, y_touch = contact(least)
    if least > at_feed * (1.0 + 1e-6):
        ctx.warn("tangent_pinch", "The line touches the curve away from the feed: a formula for the feed is too low.")
    else:
        x_touch, y_touch = x_feed, y_feed
    return {
        "minimum_reflux": least,
        "feed_pinch_reflux": at_feed,
        "pinch_liquid": x_touch,
        "pinch_vapor": y_touch,
        "reflux_ratio": v["reflux_factor"] * least,
        "line_slope": least / (least + 1.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Minimum reflux ratio from measured x-y data, also with a tangent pinch",
        version="1.0.0",
        summary=(
            "Least reflux ratio of a column for two components whose equilibrium is given as a table. It finds "
            "out whether the operating line first touches the curve at the feed or somewhere else, as with "
            "ethanol and water."
        ),
        keywords=(
            "minimum reflux tangent pinch",
            "tangent pinch",
            "minimum reflux non-ideal mixture",
            "ethanol water minimum reflux",
            "inflected equilibrium curve",
            "最小回流比 切点",
            "夹紧点",
            "非理想体系最小回流比",
            "乙醇水最小回流比",
            "平衡线下凹",
        ),
        inputs=(
            Param(
                "equilibrium",
                "Measured equilibrium of the light component, with rising liquid fractions.",
                kind="table",
                min_rows=3,
                max_rows=60,
                fields=(
                    fraction("liquid", "Mole fraction in the liquid.", "x_i"),
                    fraction("vapor", "Mole fraction in the vapour.", "y_i"),
                ),
            ),
            inner_fraction("feed_fraction", "Mole fraction of the light component in the feed.", "x_F"),
            Param(
                "feed_quality",
                "Thermal condition of the feed: 1 for a boiling liquid, 0 for a saturated vapour.",
                symbol="q",
                default=1.0,
                default_reason="boiling liquid",
                hard_min=0.0,
                hard_max=5.0,
            ),
            inner_fraction("top_fraction", "Mole fraction of the light component in the distillate.", "x_D"),
            inner_fraction("bottom_fraction", "Mole fraction of the light component in the bottoms.", "x_W"),
            positive(
                "reflux_factor",
                "Reflux ratio of the design over the least one.",
                "1",
                "f_R",
                default=1.3,
                default_reason="middle of the usual range of 1.05 to 1.5",
                hard_max=1000.0,
            ),
        ),
        outputs=(
            Output("minimum_reflux", "Least reflux ratio.", "1", "R_m"),
            Output("feed_pinch_reflux", "Reflux ratio with which the lines meet on the curve at the feed.", "1", "R_F"),
            Output("pinch_liquid", "Liquid at the point of contact.", "1", "x_p"),
            Output("pinch_vapor", "Vapour at the point of contact.", "1", "y_p"),
            Output("reflux_ratio", "Reflux ratio of the design.", "1", "R"),
            Output("line_slope", "Slope of the upper operating line at the least reflux.", "1", "s_m"),
        ),
        formulas=(
            "feed: (1 − q)·y = x_F − q·x",
            "R_F = (x_D − y_F)/(y_F − x_F*), at the feed line on the curve (x_F*, y_F)",
            "upper line: s = max[(x_D − y)/(x_D − x)] for x from the feed line to x_D",
            "R_m = s/(1 − s)",
            "lower line: it must stay below the curve between x_W and the feed line",
            "R = f_R·R_m",
        ),
        assumptions=(
            "Straight lines between the points of the table.",
            "Constant molar flows and a total condenser.",
        ),
        limitations=(
            (
                "The result is only as good as the points near the contact: measure or calculate them close together "
                "there."
            ),
            "Without an inflected curve mechanical/S-4012 gives the same with a relative volatility.",
            "Beyond an azeotrope no reflux is enough; the calculation then refuses.",
        ),
        sources=(PINCH,),
        related=(
            "mechanical/S-4012",
            "mechanical/X-1201",
            "mechanical/X-1203",
            "mechanical/X-1213",
            "mechanical/X-2008",
        ),
        formula=_formula,
    )
)
