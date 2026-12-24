"""mechanical/R-3403 — Moments of a hollow floor on columns by coefficients (JGJ/T 268)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._shaped import between
from ._voided import SCOPE_VOIDED, jgj268

CALC_ID = "mechanical/R-3403"
# outer support, span, inner support: 5.4.6 with its table
SPANS = {
    "inner": (0.65, 0.35, 0.65),
    "end_simple": (0.0, 0.63, 0.75),
    "end_beams": (0.16, 0.57, 0.70),
    "end_no_beam": (0.26, 0.52, 0.70),
    "end_edge_beam": (0.30, 0.50, 0.70),
    "end_fixed": (0.65, 0.35, 0.65),
}


def _over(ratio: float, values: tuple[float, float, float]) -> float:
    """Table 5.4.7 between l2/l1 = 0.5, 1 and 2."""
    return between(((0.5, values[0]), (1.0, values[1]), (2.0, values[2])), ratio)


def _formula(v, ctx):
    first, second = v["span"], v["span_across"]
    ratio = second / first
    if not 0.5 * (1.0 - 1e-9) <= ratio <= 2.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: one side of the panel is more than twice the other. 5.4.1 does not allow the coefficients.",
            hint="Use a frame analysis.",
        )
    if v["clear_span"] > first:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: clear_span is longer than span.",
            hint="clear_span goes from face to face of the columns.",
        )
    if v["live_share"] is not None and v["live_share"] > 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the live load is more than twice the dead load. 5.4.1 does not allow the coefficients.",
            hint="Use a frame analysis.",
        )
    width = second if v["strip_width"] is None else v["strip_width"]
    clear = max(v["clear_span"], 0.65 * first)
    total = v["load"] * width * clear**2 / 8.0
    kind = v["span_kind"]
    outer, middle, inner = (share * total for share in SPANS[kind])
    beam = min(v["beam_stiffness"] * ratio, 1.0)
    twist = min(v["twist_stiffness"] / 2.0, 1.0)
    strong = _over(ratio, (0.90, 0.75, 0.45))
    at_inner = 0.75 + beam * (strong - 0.75)
    at_outer = 1.0 + twist * (at_inner - 1.0) if kind != "inner" else at_inner
    at_middle = 0.60 + beam * (strong - 0.60)
    of_beam = 0.85 * beam
    result = {
        "total_moment": total,
        "clear_span_used": clear,
        "column_strip": width / 2.0,
        "beam_share": 100.0 * of_beam,
    }
    for name, moment, share in (("outer", outer, at_outer), ("middle", middle, at_middle), ("inner", inner, at_inner)):
        if name == "outer" and kind == "inner":
            continue
        result[f"{name}_moment"] = moment
        result[f"{name}_column_strip"] = moment * share * (1.0 - of_beam)
        result[f"{name}_beam"] = moment * share * of_beam
        result[f"{name}_middle_strip"] = moment * (1.0 - share)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moments of a hollow floor on columns by coefficients (JGJ/T 268)",
        version="1.0.0",
        summary="Shares the total moment of one span of a hollow flat floor between supports and span, and between column strip, beam and middle strip, by the coefficient method of JGJ/T 268.",
        keywords=(
            "hollow floor",
            "flat slab",
            "direct design method",
            "column strip",
            "middle strip",
            "total static moment",
            "空心楼盖",
            "经验系数法",
            "柱上板带",
            "跨中板带",
            "总弯矩",
            "柱支承楼盖",
            "JGJ/T 268",
        ),
        inputs=(
            positive("span", "Span in the direction of the design, between the centres of the columns.", "m", "l_1"),
            positive("span_across", "Span at right angles, the mean of both sides.", "m", "l_2"),
            positive("clear_span", "Clear span between the faces of the columns or column heads.", "m", "l_n"),
            positive("load", "Even load on the floor, design value.", "kPa", "q"),
            Param(
                "span_kind",
                "inner: a span with others on both sides. The end spans: end_simple rests freely, end_beams has beams between all columns, end_no_beam has no beams, end_edge_beam has an edge beam only, end_fixed is fixed in a wall.",
                kind="choice",
                choices=("inner", "end_simple", "end_beams", "end_no_beam", "end_edge_beam", "end_fixed"),
            ),
            positive(
                "strip_width",
                "Width of the design strip, if not l_2. At the edge of the floor: from the middle of the panel to the edge.",
                "m",
                "b",
                False,
            ),
            zero(
                "beam_stiffness",
                "Stiffness of the beam in the direction of the design over that of the slab strip, E_cb·I_b/(E_cs·I_s).",
                "1",
                "α_1",
                "no beams",
            ),
            zero(
                "twist_stiffness",
                "Twisting stiffness of the edge, E_cb·C/(2.5·E_cs·I_s).",
                "1",
                "β_t",
                "the edge twists freely",
            ),
            not_negative(
                "live_share",
                "Live load over dead load, characteristic values, for the check of the rule.",
                "1",
                "k_q",
                False,
            ),
        ),
        outputs=(
            Output("total_moment", "Total moment of the strip in this span.", "kN*m", "M_0"),
            Output("clear_span_used", "Clear span in the formula.", "m", "l_nu"),
            Output("outer_moment", "Moment at the outer support.", "kN*m", "M_1"),
            Output("middle_moment", "Moment in the span.", "kN*m", "M_2"),
            Output("inner_moment", "Moment at the inner support.", "kN*m", "M_3"),
            Output("outer_column_strip", "Slab of the column strip, outer support.", "kN*m", "M_1c"),
            Output("outer_beam", "Beam, outer support.", "kN*m", "M_1b"),
            Output("outer_middle_strip", "Middle strip, outer support.", "kN*m", "M_1m"),
            Output("middle_column_strip", "Slab of the column strip, span.", "kN*m", "M_2c"),
            Output("middle_beam", "Beam, span.", "kN*m", "M_2b"),
            Output("middle_middle_strip", "Middle strip, span.", "kN*m", "M_2m"),
            Output("inner_column_strip", "Slab of the column strip, inner support.", "kN*m", "M_3c"),
            Output("inner_beam", "Beam, inner support.", "kN*m", "M_3b"),
            Output("inner_middle_strip", "Middle strip, inner support.", "kN*m", "M_3m"),
            Output("column_strip", "Width of the column strip.", "m", "b_c"),
            Output("beam_share", "Part of the column strip moment in the beam.", "percent", "k_b"),
        ),
        formulas=(
            "M_0 = q·b·l_n²/8, l_n ≥ 0.65·l_1",
            "Inner span: 0.65·M_0 at the supports, 0.35·M_0 in the span",
            "End span: shares of outer support, span and inner support from Table 5.4.6",
            "Column strip: shares of Table 5.4.7 over l_2/l_1, α_1·l_2/l_1 and β_t, straight lines between",
            "Beam: 85 % of the column strip for α_1·l_2/l_1 ≥ 1, less in proportion below 1",
        ),
        assumptions=(
            "The load is even and covers the whole floor.",
            "The strip is one half column strip and one half middle strip wide.",
        ),
        limitations=(
            SCOPE_VOIDED,
            "5.4.1 asks for three spans at least in each direction, spans that differ by one third at most, columns out of line by one tenth of the span at most, and a live load up to twice the dead load.",
            "With beams in both directions 0.2 ≤ α_1·l_2²/(α_2·l_1²) ≤ 5 must hold.",
            "Loads right on a beam, such as a wall and its own web, are added to the beam in full.",
            "At an inner support take the larger moment of both sides. Do the same work in the other direction with the full load.",
        ),
        sources=(jgj268("5.4.1 and 5.4.4 to 5.4.10", "Coefficient method."),),
        related=(
            "mechanical/R-3401",
            "mechanical/R-3404",
            "mechanical/R-3204",
            "mechanical/R-3301",
        ),
        formula=_formula,
    )
)
