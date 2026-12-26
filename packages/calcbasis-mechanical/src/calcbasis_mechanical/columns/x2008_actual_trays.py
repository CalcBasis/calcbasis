"""mechanical/X-2008 — actual trays of a binary column from the Murphree efficiency."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, inner_fraction, own, positive, scope_error, value_error
from ._stages import minimum_reflux, vapor

CALC_ID = "mechanical/X-2008"


TRAYS = own(
    "Tray by tray count with the definition of the Murphree efficiency",
    "The vapour that leaves a tray has made up the share E of the way from the vapour that enters to the one in "
    "equilibrium with the liquid on the tray.",
)


def _count(a, line, joint, top, last, upper, lower):
    """Trays from the top until the liquid can feed the reboiler, and the tray of the feed."""
    x, feed = top, None
    for n in range(1, 5001):
        y = line(x)

        def leaving(z, y=y):
            share = upper if z > joint else lower
            return line(z) + share * (vapor(a, z) - line(z)) - y

        if leaving(last) >= 0.0:
            # even at the last liquid the tray gives more than is needed: only a part of it is used
            end = bisect(leaving, 0.0, x, 100) if leaving(0.0) < 0.0 else 0.0
            return n - 1 + (x - last) / (x - end), feed or n
        below = bisect(leaving, last, x, 100)
        if feed is None and below <= joint:
            feed = n
        if x - below < 1e-13:
            break
        x = below
    raise scope_error(CALC_ID, "more than 5000 trays are needed.", "Raise the reflux ratio.")


def _formula(v, ctx):
    a, z, q = v["relative_volatility"], v["feed_fraction"], v["feed_quality"]
    top, bottom, reflux = v["top_fraction"], v["bottom_fraction"], v["reflux_ratio"]
    if not bottom < z < top:
        raise value_error(CALC_ID, "the feed must lie between bottoms and distillate.", "Check the compositions.")
    least = minimum_reflux(CALC_ID, a, z, top, q)
    if reflux <= least * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, f"the reflux ratio is not above the least one of {least:.5g}.", "Raise the reflux ratio."
        )
    # crossing of the upper line with the line of the feed, (1 − q)·y = z − q·x
    joint = (z * (reflux + 1.0) - (1.0 - q) * top) / ((1.0 - q) * reflux + q * (reflux + 1.0))
    height = (reflux * joint + top) / (reflux + 1.0)
    if not bottom < joint < top:
        raise scope_error(CALC_ID, "the operating lines do not meet inside the column.", "Check the feed quality.")
    slope = (height - bottom) / (joint - bottom)

    def line(x):
        return (reflux * x + top) / (reflux + 1.0) if x > joint else bottom + slope * (x - bottom)

    last = bottom + (vapor(a, bottom) - bottom) / slope  # liquid to the reboiler
    if last >= top:
        raise scope_error(CALC_ID, "the reboiler alone makes this separation.", "No column is needed.")
    if last > joint:
        last = ((reflux + 1.0) * vapor(a, bottom) - top) / reflux
    upper = v["efficiency"]
    lower = v["stripping_efficiency"] if v["stripping_efficiency"] is not None else upper
    trays, feed = _count(a, line, joint, top, last, upper, lower)
    ideal, _ = _count(a, line, joint, top, last, 1.0, 1.0)
    if max(upper, lower) > 1.0:
        ctx.warn("above_one", "An efficiency above 1 needs a wide tray with liquid that is hardly mixed.")
    return {
        "trays": trays,
        "whole_trays": math.ceil(trays - 1e-9),
        "feed_tray": feed,
        "ideal_trays": ideal,
        "overall_efficiency": ideal / trays,
        "minimum_reflux": least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Actual trays of a binary column with the Murphree efficiency (McCabe-Thiele)",
        version="1.0.0",
        summary=(
            "Actual trays of a column for two components, counted tray by tray with the Murphree efficiency of "
            "the vapour, with the feed tray, the ideal trays and the overall efficiency that belongs to them."
        ),
        keywords=(
            "Murphree efficiency stages",
            "actual number of trays",
            "McCabe-Thiele real trays",
            "pseudo-equilibrium curve",
            "tray by tray calculation",
            "overall column efficiency",
            "Murphree效率",
            "实际塔板数",
            "默弗里板效率",
            "逐板计算",
            "全塔效率",
        ),
        inputs=(
            Param(
                "relative_volatility",
                "Relative volatility of the light over the heavy component.",
                symbol="α",
                hard_min=1.01,
                hard_max=1000.0,
            ),
            inner_fraction("feed_fraction", "Mole fraction of the light component in the feed.", "x_F"),
            Param(
                "feed_quality",
                "Thermal condition of the feed: 1 for a boiling liquid, 0 for a saturated vapour.",
                symbol="q",
                default=1.0,
                default_reason="boiling liquid",
                hard_min=-5.0,
                hard_max=5.0,
            ),
            inner_fraction("top_fraction", "Mole fraction of the light component in the distillate.", "x_D"),
            inner_fraction("bottom_fraction", "Mole fraction of the light component in the bottoms.", "x_W"),
            positive("reflux_ratio", "Reflux ratio.", "1", "R", hard_max=10000.0),
            Param(
                "efficiency",
                "Murphree efficiency of the vapour on the trays above the feed.",
                symbol="E_1",
                hard_min=0.02,
                hard_max=1.5,
            ),
            Param(
                "stripping_efficiency",
                "The same below the feed; without it the first value holds everywhere.",
                symbol="E_2",
                hard_min=0.02,
                hard_max=1.5,
                required=False,
            ),
        ),
        outputs=(
            Output("trays", "Actual trays without the reboiler; the last one is counted as a part.", "1", "N_A"),
            Output("whole_trays", "The same, rounded up.", "1", "N_W"),
            Output("feed_tray", "Tray on which the feed enters, counted from the top.", "1", "n_F"),
            Output("ideal_trays", "Ideal trays without the reboiler.", "1", "N_I"),
            Output("overall_efficiency", "Ideal over actual trays.", "1", "E_O"),
            Output("minimum_reflux", "Least reflux ratio.", "1", "R_m"),
        ),
        formulas=(
            "y* = α·x/[1 + (α − 1)·x]",
            "above the feed: y_o = [R·x + x_D]/(R + 1)",
            "below the feed: y_o runs from the feed point to (x_W, x_W)",
            "y_n = y_o(x_n) + E·[y*(x_n) − y_o(x_n)]",
            "x_(n+1) from y_(n+1) = y_o(x_n)",
            "E_O = N_I/N_A",
        ),
        assumptions=(
            "Constant molar flows and relative volatility, total condenser with reflux at its boiling point.",
            "The liquid on a tray is mixed, so that one efficiency describes the tray.",
            "The partial reboiler works as one ideal stage and is not counted as a tray.",
            "The feed enters where the operating lines meet.",
        ),
        limitations=(
            (
                "The efficiency must be known, from a test with mechanical/X-3208, from mechanical/X-3203 or from the "
                "maker."
            ),
            (
                "The overall efficiency is not the Murphree one: they agree only when operating line and equilibrium "
                "are parallel."
            ),
        ),
        sources=(TRAYS,),
        related=(
            "mechanical/S-4012",
            "mechanical/S-4010",
            "mechanical/X-3203",
            "mechanical/X-3208",
        ),
        formula=_formula,
    )
)
