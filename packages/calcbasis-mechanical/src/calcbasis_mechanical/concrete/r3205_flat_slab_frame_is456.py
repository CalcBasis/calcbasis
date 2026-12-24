"""mechanical/R-3205 — Flat slab by the equivalent frame method (IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    SCOPE_IS,
    is456,
)
from ._beam import (
    statics,
)
from ._floor_frame import floor_frame, largest_sag

CALC_ID = "mechanical/R-3205"


def _formula(v, ctx):
    span, across, count = v["span"], v["cross_span"], int(v["spans"])
    deep, wide = v["column_depth"] / 1e3, v["column_width"] / 1e3
    face = min(deep / 2.0, 0.175 * span)
    if deep >= 0.5 * span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: column_depth is above half of the span.",
            hint="Enter the column in mm and the span in m.",
        )
    slab = across * (v["slab_thickness"] / 1e3) ** 3 / 12.0 / span
    column = wide * deep**3 / 12.0
    joint = 4.0 * column / v["lower_height"]
    if v["upper_height"] is not None:
        joint += 4.0 * column / v["upper_height"]
    dead, live = v["dead_load"] * across, v["live_load"] * across

    def run(pattern):
        loads = [dead + share * live for share in pattern]
        ends, _ = floor_frame([span] * count, loads, [slab] * count, [joint] * (count + 1))
        sag = [largest_sag(span, load, *pair) for load, pair in zip(loads, ends, strict=True)]
        cut = []
        for load, (left, right) in zip(loads, ends, strict=True):
            push = load * span / 2.0
            tilt = (left - right) / span
            cut.append(
                (
                    left - (push + tilt) * face + load * face**2 / 2.0,
                    right - (push - tilt) * face + load * face**2 / 2.0,
                )
            )
        return sag, cut

    patterns = [[1.0] * count]
    if live > 0.75 * dead * (1.0 + 1e-9):
        patterns += [[0.75 if i % 2 == k else 0.0 for i in range(count)] for k in (0, 1)]
        patterns += [[0.75 if i in (k - 1, k) else 0.0 for i in range(count)] for k in range(1, count)]
    runs = [run(pattern) for pattern in patterns]
    sag = [max(r[0][i] for r in runs) for i in range(count)]
    at = [
        max(max(r[1][i][0] if i < count else -math.inf, r[1][i - 1][1] if i > 0 else -math.inf) for r in runs)
        for i in range(count + 1)
    ]
    strip = min(across, span) / 2.0
    result = {
        "static_moment": (dead + live) * (span - 2.0 * face) ** 2 / 8.0,
        "column_strip": strip,
        "middle_strip": across - strip,
        "edge_support": at[0],
        "edge_span": sag[0],
        "edge_span_column": 0.6 * sag[0],
        "edge_span_middle": 0.4 * sag[0],
        "first_support": at[1],
        "first_support_column": 0.75 * at[1],
        "first_support_middle": 0.25 * at[1],
        "patterns": float(len(patterns)),
    }
    result["edge_support_column"] = at[0] * (strip / across if wide >= 0.75 * across * (1.0 - 1e-9) else 1.0)
    if count > 2:
        result.update({"inner_span": max(sag[1:-1]), "inner_span_column": 0.6 * max(sag[1:-1])})
    if count > 3:
        result.update({"inner_support": max(at[2:-2]), "inner_support_column": 0.75 * max(at[2:-2])})
    if len(patterns) > 1:
        ctx.warn(
            "pattern_loads",
            "The live load is above three quarters of the dead load, so three quarters of it were also placed in patterns.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Flat slab by the equivalent frame method (IS 456)",
        version="1.0.0",
        summary="Moments of a flat slab without drops as a row of equal spans on columns, with the load patterns of the code, at the faces of the columns and split into column and middle strips, to IS 456:2000, clause 31.5.",
        keywords=(
            "flat slab",
            "equivalent frame method",
            "column strip",
            "middle strip",
            "pattern loading",
            "IS 456",
            "Indian standard",
            "印度规范",
            "无梁楼盖",
            "等代框架法",
            "柱上板带",
        ),
        inputs=(
            positive("span", "Span in the direction of the frame, from centre to centre of the columns.", "m", "l_1"),
            positive("cross_span", "Span across it. This is the width of the frame.", "m", "l_2"),
            Param(
                "spans",
                "Number of equal spans, from 2 to 6.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=2.0,
                hard_max=6.0,
            ),
            positive("slab_thickness", "Thickness of the slab.", "mm", "D"),
            positive(
                "column_depth",
                "Side of the column along the span. For a round column 0.886 of the diameter.",
                "mm",
                "c_1",
            ),
            positive("column_width", "Side of the column across the span.", "mm", "c_2"),
            positive("lower_height", "Height of the columns below the slab.", "m", "h_1"),
            positive(
                "upper_height", "Height of the columns above the slab. Leave it out for the roof.", "m", "h_2", False
            ),
            not_negative("dead_load", "Design dead load with its load factor.", "kPa", "w_d"),
            not_negative("live_load", "Design live load with its load factor.", "kPa", "w_l"),
        ),
        outputs=(
            Output("edge_support", "Largest moment at the face of the edge column.", "kN*m", "M_1"),
            Output("edge_support_column", "Part of it in the column strip.", "kN*m", "M_1c"),
            Output("edge_span", "Largest moment in the first span.", "kN*m", "M_2"),
            Output("edge_span_column", "Part in the column strip.", "kN*m", "M_2c"),
            Output("edge_span_middle", "Part in the middle strip.", "kN*m", "M_2m"),
            Output("first_support", "Largest moment at the face of the first inner column.", "kN*m", "M_3"),
            Output("first_support_column", "Part in the column strip.", "kN*m", "M_3c"),
            Output("first_support_middle", "Part in the middle strip.", "kN*m", "M_3m"),
            Output("inner_span", "Largest moment in the inner spans.", "kN*m", "M_4"),
            Output("inner_span_column", "Part in the column strip.", "kN*m", "M_4c"),
            Output("inner_support", "Largest moment at the faces of the other inner columns.", "kN*m", "M_5"),
            Output("inner_support_column", "Part in the column strip.", "kN*m", "M_5c"),
            Output("static_moment", "Static moment of one span between the critical sections.", "kN*m", "M_0"),
            Output("column_strip", "Width of the column strip.", "m", "b_c"),
            Output("middle_strip", "Width of the middle strip.", "m", "b_m"),
            Output("patterns", "Number of load patterns that were checked.", "1", "n_p"),
        ),
        formulas=(
            "I_s = l_2·D³/12, I_c = c_2·c_1³/12, columns fixed at their far ends",
            "Load w = (w_d + w_l)·l_2 on all spans",
            "If w_l > 0.75·w_d also (w_d + 0.75·w_l)·l_2 on every second span, and on the two spans next to a support",
            "Moment at the face: M_f = M − V·a + w·a²/2, a = min(c_1/2, 0.175·l_1)",
            "Column strip: 60 % in the span, 75 % at inner supports, 100 % at edge columns, or b_c/l_2 if c_2 ≥ 0.75·l_2",
            "b_c = 0.5·min(l_1, l_2), b_m = l_2 − b_c",
            "M_0 = (w_d + w_l)·l_2·(l_1 − 2·a)²/8",
        ),
        assumptions=(
            "Gross concrete sections. All spans and columns are the same.",
            "The remaining quarter of the live load is not used in the patterns, as the code allows.",
        ),
        limitations=(
            SCOPE_IS,
            "No drops, column heads and beams. They change the stiffness along the span.",
            "The code lets you lower the moments if positive and mean negative moment together are above the static moment and the slab meets the limits of the direct method (31.5.4). This is not done here.",
            "Check punching with mechanical/R-3308, with the moment that goes into the column.",
            "Edge frames along the building have half the width and need their own calculation.",
        ),
        sources=(
            is456("31.5", "Equivalent frame method."),
            is456("31.1.1", "Widths of the strips."),
            statics,
        ),
        related=(
            "mechanical/R-3204",
            "mechanical/R-3308",
            "mechanical/R-3203",
            "mechanical/R-1411",
        ),
        formula=_formula,
    )
)
