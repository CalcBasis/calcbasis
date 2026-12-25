"""mechanical/R-3201 — Moments of a flat slab by coefficients (GB/T 50130)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ..loads._gb_live_sources import gb55001
from ._flat_slab import LOADS, SCOPE_LIFT, SHIFT, design_loads, gb50130

CALC_ID = "mechanical/R-3201"
# Table 4.3.3: shares of the total moment
SHARES = {
    "support_column": 0.50,
    "support_middle": 0.17,
    "inner_span_column": 0.18,
    "inner_span_middle": 0.15,
    "end_span_column": 0.26,
    "end_span_middle": 0.22,
    "edge_column": 0.33,
    "edge_middle": 0.04,
}


def _formula(v, ctx):
    span, across, head = v["span"], v["cross_span"], v["head_width"]
    reasons = []
    if v["live_load"] > 2.0 * v["dead_load"] * (1.0 + 1e-9):
        reasons.append("the live load is above twice the dead load")
    if max(span, across) > 1.5 * min(span, across) * (1.0 + 1e-9):
        reasons.append("the long side of the panel is above 1.5 times the short side")
    if v["span_ratio"] > 1.2 * (1.0 + 1e-9):
        reasons.append("the largest span is above 1.2 times the smallest")
    if reasons:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the coefficients do not apply: {', and '.join(reasons)}.",
            hint="Use the equivalent frame, mechanical/R-3202.",
        )
    if head >= span:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the column head is wider than the span.", hint="head_width is in m."
        )
    load = sum(design_loads(v, CALC_ID))
    net = span - (1.0 if v["direction"] == "x" else 2.0) * head / 3.0
    total = load * across * net**2 / 8.0
    result = {"total_moment": total, "design_load": load, "net_span": net}
    result.update({name: share * total for name, share in SHARES.items()})
    if v["shift"] == "yes":
        for place in ("support", "edge"):
            moved = 0.1 * result[f"{place}_column"]
            result[f"{place}_column"] -= moved
            result[f"{place}_middle"] += moved
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moments of a flat slab by coefficients (GB/T 50130)",
        version="1.0.0",
        summary="Total moment of one bay of a flat slab on columns and its parts in the column strip and the middle strip, at the supports and in the spans, with the coefficients of GB/T 50130, 4.3.3.",
        keywords=(
            "flat slab",
            "coefficient method",
            "column strip",
            "middle strip",
            "total static moment",
            "lift slab",
            "column head",
            "无梁楼盖",
            "经验系数法",
            "柱上板带",
            "跨中板带",
            "升板结构",
            "板柱结构",
            "GB/T 50130",
        ),
        inputs=(
            Param(
                "direction",
                "Which of the two equations to use. x: equation 4.3.3-1, which takes off one third of the column head. y: equation 4.3.3-2, which takes off two thirds.",
                kind="choice",
                choices=("x", "y"),
                default="x",
                default_reason="the safe one of the two",
            ),
            positive("span", "Span in the direction of the moment.", "m", "l"),
            positive("cross_span", "Width of the slab that belongs to this row of columns.", "m", "b"),
            zero(
                "head_width", "Width of the column head in the direction of the moment.", "m", "b_ce", "no column head"
            ),
            Param(
                "spans",
                "Number of spans in this direction. At least three are needed.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=3.0,
            ),
            Param(
                "span_ratio",
                "Largest span over smallest span in this direction.",
                unit="1",
                symbol="r_l",
                default=1.0,
                default_reason="equal spans",
                hard_min=1.0,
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
            Output("total_moment", "Total moment of one span.", "kN*m", "M"),
            Output("support_column", "At the inner supports, in the column strip.", "kN*m", "M_1"),
            Output("support_middle", "At the inner supports, in the middle strip.", "kN*m", "M_2"),
            Output("inner_span_column", "In the inner spans, in the column strip.", "kN*m", "M_3"),
            Output("inner_span_middle", "In the inner spans, in the middle strip.", "kN*m", "M_4"),
            Output("end_span_column", "In the end span, in the column strip.", "kN*m", "M_5"),
            Output("end_span_middle", "In the end span, in the middle strip.", "kN*m", "M_6"),
            Output("edge_column", "At the edge support, in the column strip.", "kN*m", "M_7"),
            Output("edge_middle", "At the edge support, in the middle strip.", "kN*m", "M_8"),
            Output("design_load", "Load with its factors.", "kPa", "q"),
            Output("net_span", "Span in the equation.", "m", "l_n"),
        ),
        formulas=(
            "q = γ_G·g_k + γ_Q·q_k",
            "M = q·b·l_n²/8",
            "Direction x: l_n = l − b_ce/3; direction y: l_n = l − 2·b_ce/3",
            "Supports: M_1 = 0.50·M, M_2 = 0.17·M; inner spans: M_3 = 0.18·M, M_4 = 0.15·M",
            "End span: M_5 = 0.26·M, M_6 = 0.22·M; edge support: M_7 = 0.33·M, M_8 = 0.04·M",
            "With the shift: 0.1·M_1 goes to M_2, and 0.1·M_7 goes to M_8",
        ),
        assumptions=(
            "The moments are for the full width of a strip, not for one metre. Moments at supports pull the top of the slab.",
        ),
        limitations=(
            SCOPE_LIFT,
            "In the text we read, the two printed equations differ: one third of the column head in direction x and two thirds in direction y. We found no reason for it. Direction x gives the larger moment.",
            "The slab has no part that sticks out beyond the edge columns.",
            "Check punching with mechanical/R-3301 or R-3302.",
        ),
        sources=(
            gb50130("4.3.2 and 4.3.3", "Conditions, equations and Table 4.3.3."),
            gb55001("3.1.13", "Partial factors."),
        ),
        related=(
            "mechanical/R-3202",
            "mechanical/R-3204",
            "mechanical/R-3301",
        ),
        formula=_formula,
    )
)
