"""mechanical/R-3202 — Flat slab by the equivalent frame (GB/T 50130)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ..loads._gb_live_sources import gb55001
from ._beam import (
    statics,
)
from ._flat_slab import LOADS, SCOPE_LIFT, SHIFT, design_loads, gb50130
from ._floor_frame import floor_frame, largest_sag

CALC_ID = "mechanical/R-3202"


def _formula(v, ctx):
    span, across, count = v["span"], v["cross_span"], int(v["spans"])
    if max(span, across) > 2.0 * min(span, across) * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the long side of the panel is above twice the short side. The shares of the strips end there.",
            hint="Use a finite element model of the slab.",
        )
    deep, wide = v["column_depth"] / 1e3, v["column_width"] / 1e3
    face = v["stiff_zone"] / 2.0
    if max(deep, v["stiff_zone"]) >= 0.5 * span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column or its stiff zone is above half of the span.",
            hint="column_depth is in mm, stiff_zone and span are in m.",
        )
    slab = across * (v["slab_thickness"] / 1e3) ** 3 / 12.0 / span
    column = v["column_share"] * wide * deep**3 / 12.0
    joint = 4.0 * column / v["lower_height"]
    if v["upper_height"] is not None:
        joint += 4.0 * column / v["upper_height"]
    dead, live = (load * across for load in design_loads(v, CALC_ID))
    patterns = [[1.0] * count]
    if live > 0.0:
        patterns += [[1.0 if i % 2 == k else 0.0 for i in range(count)] for k in (0, 1)]
        patterns += [
            [1.0 if (i - k) % 2 == (0 if i >= k else 1) else 0.0 for i in range(count)] for k in range(1, count)
        ]
    sag, at = [-math.inf] * count, [-math.inf] * (count + 1)
    for pattern in patterns:
        loads = [dead + share * live for share in pattern]
        ends, _ = floor_frame([span] * count, loads, [slab] * count, [joint] * (count + 1))
        for i, (load, (left, right)) in enumerate(zip(loads, ends, strict=True)):
            push, tilt = load * span / 2.0, (left - right) / span
            sag[i] = max(sag[i], largest_sag(span, load, left, right))
            at[i] = max(at[i], left - (push + tilt) * face + load * face**2 / 2.0)
            at[i + 1] = max(at[i + 1], right - (push - tilt) * face + load * face**2 / 2.0)
    edge_column, inner_column = (0.81, 0.675) if v["shift"] == "yes" else (0.90, 0.75)
    edge, first = max(at[0], at[-1]), max(at[1], at[-2])
    result = {
        "edge_support": edge,
        "edge_column": edge_column * edge,
        "edge_middle": (1.0 - edge_column) * edge,
        "end_span": sag[0],
        "end_span_column": 0.55 * sag[0],
        "end_span_middle": 0.45 * sag[0],
        "first_support": first,
        "first_column": inner_column * first,
        "first_middle": (1.0 - inner_column) * first,
        "patterns": float(len(patterns)),
        "stiffness_ratio": joint / (4.0 * slab),
    }
    if count > 2:
        inner = max(sag[1:-1])
        result.update({"inner_span": inner, "inner_span_column": 0.55 * inner, "inner_span_middle": 0.45 * inner})
    if count > 3:
        result.update({"inner_support": max(at[2:-2]), "inner_column": inner_column * max(at[2:-2])})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Flat slab by the equivalent frame (GB/T 50130)",
        version="1.0.0",
        summary="Moments of a flat slab as a row of equal spans on columns, with the live load in its worst places, at the edge of the stiff zone of a column head, and split into column strip and middle strip, to GB/T 50130, 4.3.4 and 4.3.5.",
        keywords=(
            "flat slab",
            "equivalent frame method",
            "column strip",
            "middle strip",
            "pattern loading",
            "column head",
            "无梁楼盖",
            "等代框架法",
            "柱上板带",
            "跨中板带",
            "升板结构",
            "板柱结构",
            "GB/T 50130",
        ),
        inputs=(
            positive("span", "Span in the direction of the frame, from centre to centre of the columns.", "m", "l_1"),
            positive(
                "cross_span", "Width of the frame: the distance between the centre lines of the two panels.", "m", "l_2"
            ),
            Param(
                "spans",
                "Number of equal spans, from 2 to 6.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=2.0,
                hard_max=6.0,
            ),
            positive("slab_thickness", "Thickness of the slab.", "mm", "h"),
            positive("column_depth", "Side of the column in the direction of the span.", "mm", "c_1"),
            positive("column_width", "Side of the column across the span.", "mm", "c_2"),
            positive("lower_height", "Height of the columns below the slab.", "m", "h_1"),
            positive(
                "upper_height", "Height of the columns above the slab. Leave it out for the roof.", "m", "h_2", False
            ),
            Param(
                "column_share",
                "Share of the stiffness of the columns that reaches the slab: k_ec/Σk_c of mechanical/R-7301.",
                unit="1",
                symbol="r_c",
                default=1.0,
                default_reason="the whole width of the slab turns with the column",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            zero(
                "stiff_zone",
                "Length of the stiff zone over the column head, in the direction of the span (Appendix C of the standard).",
                "m",
                "b_r",
                "no column head, moments at the centre of the columns",
            ),
            *LOADS,
            Param(
                "dead_factor",
                "Partial factor of the dead load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "live_factor",
                "Partial factor of the live load.",
                unit="1",
                symbol="γ_Q",
                default=1.5,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=2.0,
            ),
            SHIFT,
        ),
        outputs=(
            Output("edge_support", "Largest moment at the edge support.", "kN*m", "M_1"),
            Output("edge_column", "Its part in the column strip.", "kN*m", "M_1c"),
            Output("edge_middle", "Its part in the middle strip.", "kN*m", "M_1m"),
            Output("end_span", "Largest moment in the end span.", "kN*m", "M_2"),
            Output("end_span_column", "Its part in the column strip.", "kN*m", "M_2c"),
            Output("end_span_middle", "Its part in the middle strip.", "kN*m", "M_2m"),
            Output("first_support", "Largest moment at the first inner support.", "kN*m", "M_3"),
            Output("first_column", "Its part in the column strip.", "kN*m", "M_3c"),
            Output("first_middle", "Its part in the middle strip.", "kN*m", "M_3m"),
            Output("inner_span", "Largest moment in the inner spans.", "kN*m", "M_4"),
            Output("inner_span_column", "Its part in the column strip.", "kN*m", "M_4c"),
            Output("inner_span_middle", "Its part in the middle strip.", "kN*m", "M_4m"),
            Output("inner_support", "Largest moment at the other inner supports.", "kN*m", "M_5"),
            Output("inner_column", "Its part in the column strip.", "kN*m", "M_5c"),
            Output("patterns", "Number of load patterns that were checked.", "1", "n_p"),
            Output("stiffness_ratio", "Stiffness of the columns at a joint over that of one span of slab.", "1", "r_k"),
        ),
        formulas=(
            "I_s = l_2·h³/12, I_c = r_c·c_2·c_1³/12, columns fixed at their far ends",
            "Loads for one metre of the frame: γ_G·g_k·l_2 on all spans, γ_Q·q_k·l_2 on all spans, on every second span, or on both sides of a support and then on every second span",
            "Moment at the edge of the stiff zone: M_f = M − V·b_r/2 + w·b_r²/8",
            "Column strip: 75 % at inner supports, 90 % at the edge support, 55 % in the spans; the middle strip takes the rest",
            "With the shift the column strip keeps 67.5 % and 81 % at the supports",
            "r_k = Σ(4·I_c/h_i)/(4·I_s/l_1)",
        ),
        assumptions=(
            "Gross concrete sections. All spans and columns are the same.",
            "The slab has the same stiffness over the whole span. The stiffer part at the columns is left out.",
        ),
        limitations=(
            SCOPE_LIFT,
            "The moments are for the full width of a strip. Moments at supports pull the top of the slab.",
            "Without a column head the moments are at the centre of the columns, which is on the safe side.",
            "Edge frames along the building have half the width and need their own calculation.",
            "Wind and earthquakes need a frame of smaller width (mechanical/R-7301).",
            "Check punching with mechanical/R-3301 or R-3303.",
        ),
        sources=(
            gb50130("4.3.4, 4.3.5 and Table 4.2.2", "Equivalent frame and shares of the strips."),
            gb55001("3.1.13", "Partial factors."),
            statics,
        ),
        related=(
            "mechanical/R-3201",
            "mechanical/R-7301",
            "mechanical/R-3205",
        ),
        formula=_formula,
    )
)
