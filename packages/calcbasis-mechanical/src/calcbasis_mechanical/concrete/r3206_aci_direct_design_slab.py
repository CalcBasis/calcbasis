"""mechanical/R-3206 — Two-way slab moments by the direct design method (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._aci import (
    SCOPE_CODES,
    aci318,
)

CALC_ID = "mechanical/R-3206"
# end spans: outer negative, positive and inner negative moment over the static moment (13.6.3.3)
ENDS = {
    "unrestrained": (0.0, 0.63, 0.75),
    "beams_on_all_lines": (0.16, 0.57, 0.70),
    "no_edge_beam": (0.26, 0.52, 0.70),
    "edge_beam": (0.30, 0.50, 0.70),
    "fully_restrained": (0.65, 0.35, 0.65),
}


def blend(low, high, x):
    return low + (high - low) * x


def stiff_share(ratio):
    """Share of a column strip beside stiff beams, for l_2/l_1: 90, 75 and 45 % at 0.5, 1 and 2."""
    return blend(90.0, 75.0, (ratio - 0.5) / 0.5) if ratio <= 1.0 else blend(75.0, 45.0, ratio - 1.0)


def _formula(v, ctx):
    along, across, column = v["span"], v["cross_span"], v["column_width"] / 1000.0
    dead, live = v["dead_load"], v["live_load"]
    if live > 2.0 * dead * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the live load must not be above twice the dead load (13.6.1.5).",
            hint="Use the equivalent frame method.",
        )
    ratio = across / along
    if not 0.5 * (1.0 - 1e-9) <= ratio <= 2.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the longer side of a panel must not be more than twice the shorter one (13.6.1.2).",
            hint="Treat it as a one-way slab.",
        )
    if column >= along:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: column_width must be below the span.",
            hint="column_width is in mm, the spans are in m.",
        )
    clear = max(along - column, 0.65 * along)
    load = v["dead_factor"] * dead + v["live_factor"] * live
    static = load * across * clear**2 / 8.0
    stiff = min(v["beam_ratio"] * ratio, 1.0)
    edge = min(v["edge_torsion"] / 2.5, 1.0)
    place = v["panel"]
    if place == "beams_on_all_lines" and v["beam_ratio"] <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a slab with beams on all lines needs beam_ratio.",
            hint="It is the stiffness of the beam over the stiffness of the slab, E·I over E·I.",
        )
    outer, middle, inner = (None, 0.35, 0.65) if place == "inner" else ENDS[place]
    wide = stiff_share(ratio)
    share_inner = blend(75.0, wide, stiff)
    share_middle = blend(60.0, wide, stiff)
    share_outer = blend(100.0, blend(75.0, wide, stiff), edge)
    beam = 85.0 * stiff
    result = {
        "static_moment": static,
        "design_load": load,
        "clear_span": clear,
        "inner_moment": inner * static,
        "span_moment": middle * static,
        "column_inner": inner * static * share_inner / 100.0,
        "column_span": middle * static * share_middle / 100.0,
        "middle_inner": inner * static * (1.0 - share_inner / 100.0),
        "middle_span": middle * static * (1.0 - share_middle / 100.0),
        "strip_width": min(along, across) / 2.0,
        "inner_share": share_inner,
        "span_share": share_middle,
        "beam_share": beam,
        "column_moment": 0.07 * 0.5 * v["live_factor"] * live * across * clear**2,
    }
    if outer:
        result |= {
            "outer_moment": outer * static,
            "column_outer": outer * static * share_outer / 100.0,
            "middle_outer": outer * static * (1.0 - share_outer / 100.0),
            "outer_share": share_outer,
        }
    if place not in ("inner", "unrestrained"):
        result["edge_transfer"] = 0.3 * static
    if v["spans"] < 3:
        ctx.warn("too_few_spans", "The method needs at least three spans in each direction (13.6.1.1).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Two-way slab moments by the direct design method (ACI 318-95)",
        version="1.0.0",
        summary="Total static moment of a slab panel on columns, its share at the supports and in the span, in the column strip, the middle strip and the beam, with the conditions of ACI 318-95, 13.6.",
        keywords=(
            "direct design method",
            "flat plate",
            "flat slab",
            "column strip",
            "middle strip",
            "static moment",
            "two-way slab",
            "ACI 318",
            "直接设计法",
            "无梁楼盖",
            "柱上板带",
            "跨中板带",
            "总静力弯矩",
            "美标无梁楼盖",
        ),
        inputs=(
            positive("span", "Span between the column centres in the direction of the moments.", "m", "l_1"),
            positive(
                "cross_span",
                "Width of the design strip: span between the column centres across it. Beside an edge, half of the panel plus the part up to the edge.",
                "m",
                "l_2",
            ),
            positive(
                "column_width",
                "Side of the column or column head along the span. For a round column take 0.89 times its diameter, the square of the same area.",
                "mm",
                "c_1",
            ),
            positive("dead_load", "Dead load, without load factor.", "kPa", "q_D"),
            not_negative("live_load", "Live load, without load factor.", "kPa", "q_L"),
            Param("spans", "Number of spans in this direction.", whole=True, unit="1", symbol="n", hard_min=2),
            Param(
                "panel",
                "inner: an inner span. The others are end spans: unrestrained at the outer edge, beams on all lines between the columns, no beams at all, only an edge beam, or an outer edge held fully.",
                kind="choice",
                choices=(
                    "inner",
                    "unrestrained",
                    "beams_on_all_lines",
                    "no_edge_beam",
                    "edge_beam",
                    "fully_restrained",
                ),
            ),
            zero(
                "beam_ratio",
                "Stiffness of the beam along the span over the stiffness of the slab strip.",
                "1",
                "α_1",
                "no beam along the span",
            ),
            zero(
                "edge_torsion",
                "Torsional stiffness of the edge beam: E·C of the beam over 2·E·I of the slab.",
                "1",
                "β_t",
                "no edge beam",
            ),
            Param(
                "dead_factor",
                "Load factor of the dead load.",
                unit="1",
                symbol="γ_D",
                default=1.4,
                default_reason="9.2.1",
                hard_min=0.9,
                hard_max=1.6,
            ),
            Param(
                "live_factor",
                "Load factor of the live load.",
                unit="1",
                symbol="γ_L",
                default=1.7,
                default_reason="9.2.1",
                hard_min=1.0,
                hard_max=1.8,
            ),
        ),
        outputs=(
            Output("static_moment", "Total static moment of the panel.", "kN*m", "M_o"),
            Output("inner_moment", "Negative moment at the inner support.", "kN*m", "M_n"),
            Output("span_moment", "Positive moment.", "kN*m", "M_p"),
            Output(
                "outer_moment", "Negative moment at the outer edge. Only for end spans with a held edge.", "kN*m", "M_e"
            ),
            Output("column_inner", "Part of the column strip at the inner support, with its beam.", "kN*m", "M_nc"),
            Output("column_span", "Part of the column strip in the span.", "kN*m", "M_pc"),
            Output("column_outer", "Part of the column strip at the outer edge.", "kN*m", "M_ec"),
            Output("middle_inner", "Part of the middle strip at the inner support, in its two halves.", "kN*m", "M_nm"),
            Output("middle_span", "Part of the middle strip in the span.", "kN*m", "M_pm"),
            Output("middle_outer", "Part of the middle strip at the outer edge.", "kN*m", "M_em"),
            Output("strip_width", "Width of the column strip.", "m", "b_c"),
            Output("inner_share", "Share of the column strip at the inner support.", "percent", "k_n"),
            Output("span_share", "Share of the column strip in the span.", "percent", "k_p"),
            Output("outer_share", "Share of the column strip at the outer edge.", "percent", "k_e"),
            Output("beam_share", "Share of the column strip moments that the beam carries.", "percent", "k_b"),
            Output(
                "column_moment",
                "Moment that the columns above and below the inner support carry together, for equal spans.",
                "kN*m",
                "M_c",
            ),
            Output("edge_transfer", "Moment to transfer from the slab to an edge column.", "kN*m", "M_t"),
            Output("clear_span", "Clear span.", "m", "l_n"),
            Output("design_load", "Factored load.", "kPa", "q_u"),
        ),
        formulas=(
            "M_o = q_u·l_2·l_n²/8, q_u = γ_D·q_D + γ_L·q_L",
            "l_n = l_1 − c_1 ≥ 0.65·l_1",
            "inner span: M_n = 0.65·M_o, M_p = 0.35·M_o",
            "end span: M_e, M_p, M_n from the table in 13.6.3.3",
            "M_nc = k_n·M_n, M_pc = k_p·M_p, M_ec = k_e·M_e",
            "M_nm = M_n − M_nc, M_pm = M_p − M_pc, M_em = M_e − M_ec",
            "without beams k_n = 75 %, k_p = 60 %, k_e = 100 % for β_t = 0 and 75 % for β_t ≥ 2.5",
            "for α_1·l_2/l_1 ≥ 1: 90, 75, 45 % at l_2/l_1 = 0.5, 1, 2, straight lines between",
            "k_b = 85 % for α_1·l_2/l_1 ≥ 1, in line to 0 without beams",
            "M_c = 0.07·0.5·γ_L·q_L·l_2·l_n²",
            "M_t = 0.3·M_o, b_c = 0.5·min(l_1, l_2)",
        ),
        assumptions=(
            "The loads are gravity loads spread evenly over whole panels.",
            "The columns stand in a rectangular grid, off their lines by at most 10 % of the span.",
            "The spans on both sides of the inner support are equal for the moment of the columns.",
        ),
        limitations=(
            SCOPE_CODES,
            "Spans side by side may differ by at most a third of the longer one (13.6.1.3).",
            "With beams on all four sides, the stiffness ratio of the two directions must be 0.2 to 5 (13.6.1.6). This is not checked.",
            "Loads placed right on a beam come on top of its share.",
            "Check punching and the moment transfer at the columns with R-3307.",
        ),
        sources=(
            aci318("13.6.1", "Conditions of the method."),
            aci318("13.6.2", "Static moment."),
            aci318("13.6.3", "Negative and positive moments, edge column."),
            aci318("13.6.4 to 13.6.6", "Column strips, beams and middle strips."),
            aci318("13.6.9", "Moments of the columns."),
        ),
        related=(
            "mechanical/R-3307",
            "mechanical/R-3204",
            "mechanical/R-3203",
            "mechanical/R-3201",
        ),
        formula=_formula,
    )
)
