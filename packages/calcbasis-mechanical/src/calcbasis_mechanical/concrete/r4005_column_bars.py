"""mechanical/R-4005 — Bars and ties of a concrete column (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)
from ._column import (
    BAR_GRADE,
    least_total,
)

CALC_ID = "mechanical/R-4005"


def _formula(v, ctx):
    round_ = v["shape"] == "circle"
    b = v["width"]
    h = b if round_ or v["height"] is None else v["height"]
    if round_ and v["height"] is not None:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: a round column has no height.", hint="Give its diameter as width."
        )
    gross = math.pi * b**2 / 4.0 if round_ else b * h
    d, count = v["bar_diameter"], v["bars_width"]
    one = math.pi * d**2 / 4.0
    edge = v["cover"] + v["tie_diameter"] + d / 2.0
    if min(b, h) <= 2.0 * edge:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the cover and the bars leave no core.",
            hint="Check cover, tie_diameter and bar_diameter.",
        )
    if round_:
        total = count * one
        apart = [math.pi * (b - 2.0 * edge) / count]
        if count < 6.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a round column needs at least 6 bars.",
                hint="8 or more are better (9.3.1).",
            )
        if count < 8.0:
            ctx.warn("few_bars", "A round column should have 8 bars or more.")
    else:
        deep = v["bars_height"] if v["bars_height"] is not None else count
        if min(count, deep) < 2.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: each face needs at least 2 bars, one in each corner.",
                hint="Count the corner bars at both faces.",
            )
        total = (2.0 * count + 2.0 * deep - 4.0) * one
        apart = [(side - 2.0 * edge) / (number - 1.0) for side, number in ((b, count), (h, deep))]
        short = min(b, h)
        most = max(count, deep)
        if (short > 400.0 and most > 3.0) or (short <= 400.0 and most > 4.0):
            ctx.warn("more_ties", "One closed tie is not enough here. Add inner ties or cross ties (9.3.2).")
        if 100.0 * count * one / gross < 0.20 * (1.0 - 1e-9) or 100.0 * deep * one / gross < 0.20 * (1.0 - 1e-9):
            ctx.warn("weak_side", "Each face needs bars of at least 0.20 % of the section (Table 8.5.1).")
    ratio = 100.0 * total / gross
    least = 100.0 * least_total(v["concrete"], v["steel"])
    dense = ratio > 3.0
    tie = max(d / 4.0, 8.0 if dense else 6.0)
    spacing = min(10.0 * d, 200.0) if dense else min(400.0, b, h, 15.0 * d)
    if ratio < least * (1.0 - 1e-9):
        ctx.warn("too_little_steel", f"All bars together must reach {least:.3g} % of the section.")
    if ratio > 5.0 * (1.0 + 1e-9):
        ctx.warn("too_much_steel", "All bars together should stay below 5 % of the section.")
    if d < 12.0:
        ctx.warn("thin_bars", "Bars along the column should be at least 12 mm thick.")
    if min(apart) - d < 50.0 * (1.0 - 1e-9):
        ctx.warn("too_close", "The clear distance of the bars must be at least 50 mm.")
    if max(apart) > 300.0 * (1.0 + 1e-9):
        ctx.warn("too_far", "The bars should be at most 300 mm apart.")
    if v["tie_diameter"] < tie * (1.0 - 1e-9):
        ctx.warn("thin_ties", f"The ties must be at least {tie:.3g} mm thick.")
    if v["spacing"] is not None and v["spacing"] > spacing * (1.0 + 1e-9):
        ctx.warn("ties_too_far", f"The ties may be at most {spacing:.4g} mm apart.")
    return {
        "steel_area": total,
        "steel_ratio": ratio,
        "least_ratio": least,
        "largest_tie_spacing": spacing,
        "least_tie_diameter": tie,
        "clear_distance": min(apart) - d,
        "largest_distance": max(apart),
        "hook_length": 10.0 * v["tie_diameter"] if dense else 5.0 * v["tie_diameter"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bars and ties of a concrete column (GB/T 50010)",
        version="1.0.0",
        summary="Limits for the bars and ties of a concrete column without an earthquake: amount, distance and diameter of the bars, and diameter and spacing of the ties, to GB/T 50010, 9.3.1, 9.3.2 and 8.5.1.",
        keywords=(
            "column detailing",
            "minimum reinforcement",
            "tie spacing",
            "bar spacing",
            "柱构造",
            "柱纵筋最小配筋率",
            "箍筋间距",
            "复合箍筋",
            "纵筋间距",
            "GB 50010",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the section. For circle, width is the diameter.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="the usual column",
            ),
            positive("width", "Side of the rectangle, or the diameter of a round column.", "mm", "b"),
            positive("height", "Other side of the rectangle. Left out: a square.", "mm", "h", False),
            CONCRETE_GRADE,
            BAR_GRADE,
            positive("bar_diameter", "Diameter of the bars along the column.", "mm", "d"),
            Param(
                "bars_width",
                "Number of bars along one side b with both corners. For a round column all bars.",
                symbol="n_b",
                hard_min=2.0,
                whole=True,
            ),
            Param(
                "bars_height",
                "Number of bars along one side h with both corners. Left out: the same as bars_width.",
                symbol="n_h",
                hard_min=2.0,
                whole=True,
                required=False,
            ),
            positive("cover", "Concrete cover of the ties.", "mm", "c"),
            positive("tie_diameter", "Diameter of the ties.", "mm", "d_v"),
            positive("spacing", "Spacing of the ties, if it is known.", "mm", "s", False),
        ),
        outputs=(
            Output("steel_area", "Area of all bars.", "mm**2", "A_s"),
            Output("steel_ratio", "Bars over the gross section.", "percent", "ρ"),
            Output("least_ratio", "Least ratio of all bars.", "percent", "ρ_min"),
            Output("largest_tie_spacing", "Largest spacing of the ties.", "mm", "s_max"),
            Output("least_tie_diameter", "Least diameter of the ties.", "mm", "d_min"),
            Output("clear_distance", "Smallest clear distance of two bars, at least 50 mm.", "mm", "a_n"),
            Output(
                "largest_distance", "Largest distance of two bars from centre to centre, at most 300 mm.", "mm", "a_b"
            ),
            Output(
                "hook_length", "Straight end of the hooks of round ties, or of all ties above 3 % of bars.", "mm", "l_h"
            ),
        ),
        formulas=(
            "ρ = A_s/A, A_s = (2·n_b + 2·n_h − 4)·π·d²/4, round: n_b·π·d²/4",
            "ρ_min = 0.60, 0.55, 0.50 % for HPB300, HRB400, HRB500, 0.10 % more above C60; one face 0.20 %; at most 5 %",
            "s_max = min(400 mm, b, h, 15·d); ρ > 3 %: min(10·d, 200 mm)",
            "d_min = max(d/4, 6 mm); ρ > 3 %: max(d/4, 8 mm)",
            "a_b = (b − 2·c − 2·d_v − d)/(n_b − 1), the same with h; a_n = a_b − d ≥ 50 mm",
            "l_h = 5·d_v; ρ > 3 %: 10·d_v",
        ),
        assumptions=("All bars have the same diameter and stand evenly along the faces.",),
        limitations=(
            SCOPE,
            "In an earthquake the ends of the column need dense ties and more bars (R-4305, R-4306).",
            "A column at least 600 mm deep with bars only at two faces also needs side bars of 10 mm.",
            "Ties at laps follow 8.4.6.",
        ),
        sources=(
            gb50010("9.3.1, 9.3.2", "Bars and ties of columns."),
            gb50010("Table 8.5.1", "Least steel of compressed members."),
        ),
        related=(
            "mechanical/R-4001",
            "mechanical/R-4305",
            "mechanical/R-4306",
        ),
        formula=_formula,
    )
)
