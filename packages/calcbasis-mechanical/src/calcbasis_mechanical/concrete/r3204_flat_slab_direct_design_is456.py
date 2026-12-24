"""mechanical/R-3204 — Flat slab moments by the direct design method (IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    SCOPE_IS,
    is456,
)

CALC_ID = "mechanical/R-3204"


def _formula(v, ctx):
    along, across, column = v["span"], v["cross_span"], v["column_size"] / 1e3
    if column >= along:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: column_size must be below span.",
            hint="Give column_size in millimetres and span in metres.",
        )
    if max(along, across) > 2.0 * min(along, across) * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the longer span of the panel is more than twice the shorter one.",
            hint="Design the panel as a slab that spans one way, or by another method.",
        )
    dead, live = v["dead_load"], v["live_load"]
    if live > 3.0 * dead * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the live load is more than three times the dead load.",
            hint="Use the equivalent frame method, 31.5.",
        )
    clear = max(along - column, 0.65 * along)
    whole = (dead + live) * across * clear * clear / 8.0
    stiff, end = v["stiffness_ratio"], v["panel"] == "end"
    if end and stiff is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an end panel needs stiffness_ratio.",
            hint="It is the stiffness of the outer columns above and below over that of the slab.",
        )
    if end:
        part = 1.0 / (1.0 + 1.0 / stiff)
        inner, middle, outer = 0.75 - 0.10 * part, 0.63 - 0.28 * part, 0.65 * part
    else:
        inner, middle, outer = 0.65, 0.35, None
    raised = 1.0
    if live > 0.5 * dead * (1.0 + 1e-9):
        needed = v["least_stiffness_ratio"]
        if needed is None or stiff is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a live load above half of the dead load needs stiffness_ratio and least_stiffness_ratio.",
                hint="Read the least ratio from Table 17 of IS 456. It covers loads that act on some panels only.",
            )
        if stiff < needed:
            share = dead / live
            raised = 1.0 + (2.0 - share) / (4.0 + share) * (1.0 - stiff / needed)
            ctx.warn("soft_columns", "The columns are softer than Table 17 asks, so the positive moment is raised.")
    strip = 2.0 * min(0.25 * across, 0.25 * along)
    top, bottom = inner * whole, raised * middle * whole
    result = {
        "total_moment": whole,
        "clear_span": clear,
        "negative_moment": -top,
        "positive_moment": bottom,
        "column_strip_negative": -0.75 * top,
        "middle_strip_negative": -0.25 * top,
        "column_strip_positive": 0.6 * bottom,
        "middle_strip_positive": 0.4 * bottom,
        "column_strip_width": strip,
        "middle_strip_width": across - strip,
        "raise_factor": raised,
    }
    if outer is not None:
        result["outer_moment"] = -outer * whole
    if stiff is not None:
        beside = along if v["next_span"] is None else v["next_span"]
        long, short = max(along, beside), min(along, beside)
        if short < 2.0 / 3.0 * long * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: neighbouring spans differ by more than a third of the longer one.",
                hint="Use the equivalent frame method, 31.5.",
            )
        near = max(long - column, 0.65 * long)
        far = max(short - column, 0.65 * short)
        result["column_moment"] = (
            0.08 * ((dead + 0.5 * live) * across * near**2 - dead * across * far**2) / (1.0 + 1.0 / stiff)
        )
    if v["thickness"] is not None and v["thickness"] < 125.0 * (1.0 - 1e-9):
        ctx.warn("slab_too_thin", "A flat slab must be at least 125 mm thick.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Flat slab moments by the direct design method (IS 456)",
        version="1.0.0",
        summary="Moments of the column and middle strips of a flat slab panel and of its columns by the direct design method of IS 456:2000, clause 31.4.",
        keywords=(
            "flat slab",
            "direct design method",
            "column strip",
            "middle strip",
            "total design moment",
            "pattern loading",
            "IS 456",
            "印度规范",
            "无梁楼盖",
            "直接设计法",
            "柱上板带",
            "跨中板带",
        ),
        inputs=(
            Param(
                "panel",
                "interior for a panel between inner columns, end for one with a free edge across the span.",
                kind="choice",
                choices=("interior", "end"),
            ),
            positive("span", "Span in the direction of the moments, between the centres of the columns.", "m", "l_1"),
            positive("cross_span", "Span across it. Use the mean if the panels on both sides differ.", "m", "l_2"),
            positive(
                "column_size",
                "Size of the column or its head in the direction of the span. For a circle, 0.886 times the diameter.",
                "mm",
                "c",
            ),
            positive("dead_load", "Design dead load.", "kPa", "w_d"),
            not_negative("live_load", "Design live load.", "kPa", "w_l"),
            positive(
                "stiffness_ratio",
                "Bending stiffness of the columns above and below the slab over that of the slab, at one joint. For an end panel, of the outer columns.",
                "1",
                "α_c",
                False,
            ),
            positive(
                "least_stiffness_ratio",
                "Least value of this ratio from Table 17, if the live load is above half of the dead load.",
                "1",
                "α_min",
                False,
            ),
            positive(
                "next_span",
                "Span on the other side of the column, for its moment. Left out: the same.",
                "m",
                "l_n2",
                False,
            ),
            positive("thickness", "Thickness of the slab, to check the least one.", "mm", "t", False),
        ),
        outputs=(
            Output("total_moment", "Sum of the positive and the mean negative moment.", "kN*m", "M_o"),
            Output("negative_moment", "Moment at the inner columns. Tension at the top.", "kN*m", "M_neg"),
            Output("positive_moment", "Moment at mid-span.", "kN*m", "M_pos"),
            Output("outer_moment", "Moment at the outer columns of an end panel.", "kN*m", "M_ext"),
            Output("column_strip_negative", "Part of the column strip at the inner columns.", "kN*m", "M_c1"),
            Output("middle_strip_negative", "Part of the middle strip there.", "kN*m", "M_m1"),
            Output("column_strip_positive", "Part of the column strip at mid-span.", "kN*m", "M_c2"),
            Output("middle_strip_positive", "Part of the middle strip there.", "kN*m", "M_m2"),
            Output(
                "column_moment", "Moment for the columns above and below together at an inner support.", "kN*m", "M_col"
            ),
            Output("clear_span", "Clear span that counts.", "m", "l_n"),
            Output("column_strip_width", "Width of the column strip.", "m", "b_c"),
            Output("middle_strip_width", "Width of the middle strip.", "m", "b_m"),
            Output("raise_factor", "Factor on the positive moment for loads on some panels only.", "1", "β_s"),
        ),
        formulas=(
            "M_o = (w_d + w_l)·l_2·l_n²/8, l_n = max(l_1 − c, 0.65·l_1)",
            "Inner panel: M_neg = −0.65·M_o, M_pos = β_s·0.35·M_o",
            "End panel: M_neg = −(0.75 − 0.10·k)·M_o, M_pos = β_s·(0.63 − 0.28·k)·M_o, M_ext = −0.65·k·M_o, k = 1/(1 + 1/α_c)",
            "M_c1 = 0.75·M_neg, M_m1 = 0.25·M_neg, M_c2 = 0.60·M_pos, M_m2 = 0.40·M_pos",
            "The column strip takes all of M_ext",
            "β_s = 1 + (2 − r)/(4 + r)·(1 − α_c/α_min) for w_l > 0.5·w_d and α_c < α_min, r = w_d/w_l; else 1",
            "M_col = 0.08·[(w_d + 0.5·w_l)·l_2·l_a² − w_d·l_2·l_b²]/(1 + 1/α_c)",
            "l_a and l_b are the clear spans of the longer and the shorter of the spans l_1 and l_n2",
            "b_c = 0.5·min(l_1, l_2), b_m = l_2 − b_c",
        ),
        assumptions=(
            "The slab has at least three spans in each direction, and the panels are rectangles.",
            "Columns stand at most 10 % of the span off the grid.",
            "The moments are for the strip between the centre lines of the panels on both sides of the columns.",
        ),
        limitations=(
            SCOPE_IS,
            "End spans may be shorter than inner spans, but not longer.",
            "If the outer support is a wall or column at least 0.75·l_2 wide, the outer moment spreads evenly over l_2 (31.5.5.2).",
            "The code lets you shift each moment by up to 10 % if the sum stays M_o.",
            "Table 17 is not built in. Read the least stiffness ratio from the code.",
            "At a support use the larger moment of the two spans. For punching see mechanical/R-3308.",
        ),
        sources=(
            is456("31.4", "Direct design method."),
            is456("31.5.5", "Shares of the column and middle strips."),
            is456("31.1.1, 31.2.1", "Width of the strips and least thickness."),
        ),
        related=(
            "mechanical/R-3308",
            "mechanical/R-3209",
        ),
        formula=_formula,
    )
)
