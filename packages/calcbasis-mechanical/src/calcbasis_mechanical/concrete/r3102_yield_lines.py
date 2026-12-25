"""mechanical/R-3102 — Two-way slab by yield lines (even load)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    gb50010,
    statics,
)

CALC_ID = "mechanical/R-3102"


def _formula(v, ctx):
    short, long = v["short_side"], v["long_side"]
    if long < short:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: long_side must not be below short_side.",
            hint="Swap the two sides and their edges.",
        )
    turn = v["moment_ratio"] if v["moment_ratio"] is not None else (short / long) ** 2
    held = {
        name: v["edge_ratio"] if v[f"{name}_edge"] == "fixed" else 0.0
        for name in ("long", "other_long", "short", "other_short")
    }
    across = (math.sqrt(1.0 + held["long"]) + math.sqrt(1.0 + held["other_long"])) ** 2
    along = turn * (math.sqrt(1.0 + held["short"]) + math.sqrt(1.0 + held["other_short"])) ** 2

    def moment(first, second, one, two):
        """Moment for a unit load with the middle line along the side second, and the length of the slab that the end parts take."""
        # work: m·(one·second/first + two·first/s) = first·(second/2 - s/6)
        ratio = two * first**2 / (one * second)
        s = min(ratio * (math.sqrt(1.0 + 3.0 * second / ratio) - 1.0), second)
        return first * (second / 2.0 - s / 6.0) / (one * second / first + two * first / s), s

    normal, end = moment(short, long, across, along)
    turned, side = moment(long, short, along, across)
    unit = max(normal, turned)
    if (v["load"] is None) == (v["strength"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give either load or strength.",
            hint="load gives the moments, strength gives the load that the slab carries.",
        )
    if v["load"] is not None:
        load, middle = v["load"], v["load"] * unit
    else:
        middle = v["strength"]
        load = middle / unit
    result = {
        "short_moment": middle,
        "long_moment": turn * middle,
        "failure_load": load,
        "moment_ratio_used": turn,
        "coefficient": unit / short**2,
        "middle_line": long - end if normal >= turned else short - side,
    }
    if held["long"] or held["other_long"]:
        result["long_edge_moment"] = v["edge_ratio"] * middle
    if held["short"] or held["other_short"]:
        result["short_edge_moment"] = v["edge_ratio"] * turn * middle
    if long / short > 3.0:
        ctx.warn("one_way", "The long side is more than three times the short one. The slab carries its load one way.")
    if any(held.values()) and not 1.5 <= v["edge_ratio"] <= 2.5:
        ctx.warn(
            "edge_ratio",
            "Moments at the edges far from the elastic ones (about 1.5 to 2.5 times the span moment) need more turning and give wider cracks.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Two-way slab by yield lines (even load)",
        version="1.0.0",
        summary="Moments for which a rectangular concrete slab on four sides is designed after the yield line theory, with free or held edges, or the even load that given moments carry. GB/T 50010, 5.6.3, allows the method.",
        keywords=(
            "yield line",
            "two-way slab",
            "plastic design",
            "limit analysis",
            "slab moments",
            "Johansen",
            "双向板",
            "塑性铰线",
            "极限平衡法",
            "塑性理论",
            "板弯矩",
            "破坏机构",
            "GB 50010",
        ),
        inputs=(
            positive("short_side", "Short side.", "m", "l_1"),
            positive("long_side", "Long side.", "m", "l_2"),
            positive("load", "Even design load.", "kPa", "q", False),
            positive(
                "strength",
                "Moment strength per metre of the bars along the short side, to get the load instead.",
                "kN*m/m",
                "m_u",
                False,
            ),
            positive(
                "moment_ratio",
                "Moment strength along the long side over that along the short side. Left out: (l_1/l_2)², near the elastic moments.",
                "1",
                "α",
                False,
            ),
            Param(
                "edge_ratio",
                "Moment strength at a held edge over that in the span, same direction.",
                unit="1",
                symbol="β",
                default=2.0,
                default_reason="near the elastic ratio",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "long_edge",
                "First long edge. fixed: the slab runs on or is held, with bars at the top.",
                kind="choice",
                choices=("simple", "fixed"),
                default="simple",
                default_reason="no moment is counted at the edge",
            ),
            Param(
                "other_long_edge",
                "Second long edge.",
                kind="choice",
                choices=("simple", "fixed"),
                default="simple",
                default_reason="no moment is counted at the edge",
            ),
            Param(
                "short_edge",
                "First short edge.",
                kind="choice",
                choices=("simple", "fixed"),
                default="simple",
                default_reason="no moment is counted at the edge",
            ),
            Param(
                "other_short_edge",
                "Second short edge.",
                kind="choice",
                choices=("simple", "fixed"),
                default="simple",
                default_reason="no moment is counted at the edge",
            ),
        ),
        outputs=(
            Output("short_moment", "Moment per metre in the span for the bars along the short side.", "kN*m/m", "m_1"),
            Output("long_moment", "Moment per metre in the span for the bars along the long side.", "kN*m/m", "m_2"),
            Output("long_edge_moment", "Moment per metre at a held long edge, top in tension.", "kN*m/m", "m_1e"),
            Output("short_edge_moment", "Moment per metre at a held short edge, top in tension.", "kN*m/m", "m_2e"),
            Output("failure_load", "Even load at failure.", "kPa", "q_u"),
            Output("coefficient", "Moment over load and short side squared.", "1", "k"),
            Output("middle_line", "Length of the yield line in the middle.", "m", "l_m"),
            Output("moment_ratio_used", "Ratio of the two span moments that is used.", "1", "α_u"),
        ),
        formulas=(
            "m_1 = q·l_1·(l_2/2 − s/6)/(A·l_2/l_1 + α·B·l_1/s), largest value over s ≤ l_2",
            "A = (√(1 + β_1) + √(1 + β_2))², long edges; B = (√(1 + β_3) + √(1 + β_4))², short edges; β_i = β at a held edge, else 0",
            "s = r·(√(1 + 3·l_2/r) − 1), r = α·B·l_1²/(A·l_2)",
            "the pattern turned by 90° is tried as well; the larger m_1 counts",
            "m_2 = α·m_1, m_1e = β·m_1, m_2e = β·α·m_1",
            "k = m_1/(q·l_1²), l_m = l_2 − s, α = (l_1/l_2)² if it is left out",
        ),
        assumptions=(
            "The slab turns as four stiff parts about its edges; all bars that cross the lines yield.",
            "The same bars run through the whole span in each direction.",
        ),
        limitations=(
            "Follows GB/T 50010 with its partial revision of 2024.",
            "The method gives an upper bound: corners that lift off or thin bars cut short lower the load by up to about a tenth. Hold the corners down and put bars into them.",
            "Not for loads that repeat many times (5.6.1), and not for slabs that must not crack.",
            "The bars must stretch enough at their largest force, and the compressed depth must stay small so that the slab can turn.",
            "Cracks and deflection need their own check with elastic moments.",
        ),
        sources=(
            gb50010("5.6.1 and 5.6.3", "Allows the yield line method for slabs on four sides under an even load."),
            statics,
        ),
        related=(
            "mechanical/R-3001",
            "mechanical/R-3002",
            "mechanical/R-3107",
        ),
        formula=_formula,
    )
)
