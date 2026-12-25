"""mechanical/C-5107 — Moments of a flat raft in column strips and middle strips (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._codes import aci318
from ._gb import gb50007, jgj6, positive, zero
from ._raft_slab import PLACE, shear_share, strip_moments

CALC_ID = "mechanical/C-5107"
SCOPE = "Follows GB 50007-2011, 8.4.14 and 8.4.16. The shares of the strips come from ACI 318-95, 13.6."


def _formula(v, ctx):
    result = strip_moments(v["net_pressure"], v, CALC_ID)
    h, across, moment = v["height"], v["support_width"], v["unbalanced_moment"]
    width = min(across + h / 1000.0, min(v["span"], v["cross_span"]) / 4.0)
    result["effective_width"] = width
    result["effective_moment"] = 0.5 * result["column_support_moment"] * result["column_strip_width"]
    if moment > 0.0:
        h0 = v["effective_depth"]
        if h0 is None or h0 >= h:
            raise CalcError(
                "missing_input" if h0 is None else "invalid_value",
                f"{CALC_ID}: unbalanced_moment needs an effective_depth below height.",
                hint="It decides which part of the moment goes through bending.",
            )
        share = 1.0 - shear_share(v["support_size"] + h0 / 1000.0, across + h0 / 1000.0)
        result.update(bending_share=share, transferred_moment=share * moment)
        if share * moment > result["effective_moment"]:
            result["effective_moment"] = share * moment
            ctx.warn(
                "moment_governs",
                "The unbalanced moment of the column decides the bars close to it, not half of the column strip.",
            )
    if h < 1000.0 * v["span"] / 6.0 * (1.0 - 1e-9):
        ctx.warn(
            "not_stiff",
            f"The raft is thinner than 1/6 of the span ({1000.0 * v['span'] / 6.0:.4g} mm). Even pressure is then not a safe guess (8.4.14).",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moments of a flat raft in column strips and middle strips (GB 50007)",
        version="1.0.0",
        summary="Bending moments of a flat raft that is calculated as a flat slab turned upside down: static moment of a panel, its shares in the column strip and the middle strip, and the bars that must lie close to the column, to GB 50007-2011, 8.4.16, with the shares of ACI 318-95.",
        keywords=(
            "raft moments",
            "column strip",
            "middle strip",
            "inverted flat slab",
            "direct design method",
            "static moment",
            "柱下板带",
            "跨中板带",
            "倒楼盖法",
            "无梁楼盖",
            "弯矩分配",
            "平板式筏基",
            "有效宽度",
            "GB 50007",
        ),
        inputs=(
            *PLACE,
            positive(
                "net_pressure",
                "Net design pressure of the ground, without the weight of the raft and of the fill on it.",
                "kPa",
                "p_n",
            ),
            positive("span", "Span in the direction of the moments, from centre to centre.", "m", "l_1"),
            positive("cross_span", "Span across it; the mean of both sides if they differ.", "m", "l_2"),
            positive("support_size", "Side of the column along the span.", "m", "c_1"),
            positive("support_width", "Side of the column across the span.", "m", "c_2"),
            positive("height", "Thickness of the raft.", "mm", "h"),
            zero(
                "unbalanced_moment",
                "Unbalanced design moment at the critical section of the column, from mechanical/C-5102.",
                "kN*m",
                "M_unb",
                "no moment goes from the column into the raft",
            ),
            positive("effective_depth", "Effective depth of the raft, for the unbalanced moment.", "mm", "h_0", False),
        ),
        outputs=(
            Output(
                "column_support_moment", "Column strip at the inner support: tension at the bottom.", "kN*m/m", "M_cs"
            ),
            Output("column_span_moment", "Column strip in the span: tension at the top.", "kN*m/m", "M_cm"),
            Output("middle_support_moment", "Middle strip at the inner support.", "kN*m/m", "M_ms"),
            Output("middle_span_moment", "Middle strip in the span.", "kN*m/m", "M_mm"),
            Output("edge_moment", "Column strip at the outer support of an end span.", "kN*m/m", "M_e"),
            Output("static_moment", "Whole moment of the panel, support and span together.", "kN*m", "M_0"),
            Output("clear_span", "Clear span, at least 0.65 of the span.", "m", "l_n"),
            Output("column_strip_width", "Width of the column strip.", "m", "b_cs"),
            Output("middle_strip_width", "Width of the middle strip.", "m", "b_ms"),
            Output(
                "effective_width",
                "Width at the column that must hold at least half of the bars of the column strip.",
                "m",
                "b_e",
            ),
            Output("effective_moment", "Moment for the bars in this width.", "kN*m", "M_be"),
            Output("bending_share", "Part of the unbalanced moment that bending carries.", "1", "α_m"),
            Output("transferred_moment", "That part of the moment.", "kN*m", "M_b"),
        ),
        formulas=(
            "l_n = max(l_1 − c_1, 0.65·l_1)",
            "M_0 = p_n·l_2·l_n²/8",
            "b_cs = min(l_1, l_2)/2, b_ms = l_2 − b_cs",
            "M_cs = 0.75·k_s·M_0/b_cs, M_ms = 0.25·k_s·M_0/b_ms",
            "M_cm = 0.60·k_m·M_0/b_cs, M_mm = 0.40·k_m·M_0/b_ms",
            "M_e = k_e·M_0/b_cs",
            "interior: k_s = 0.65, k_m = 0.35",
            "simply_supported: 0.75, 0.63, k_e = 0; slab_edge: 0.70, 0.52, 0.26",
            "edge_beam: 0.70, 0.50, k_e = 0.30; clamped: 0.65, 0.35, 0.65",
            "b_e = min(c_2 + h, l/4), l the shorter span",
            "M_be = max(0.5·M_cs·b_cs, M_b), M_b = α_m·M_unb",
            "α_m = 1/(1 + 2/3·√((c_1 + h_0)/(c_2 + h_0)))",
        ),
        assumptions=(
            "The pressure of the ground is even over the panel, and the raft hangs on the columns like a flat slab turned upside down.",
            "At least three spans in each direction, with neighbouring spans that differ by no more than a third and columns that stand in rows.",
        ),
        limitations=(
            SCOPE,
            "GB 50007 asks for column strips and middle strips but gives no shares. The shares here are those of ACI 318-95.",
            "Bending of the raft as a whole is left out. 8.4.14 allows that only for a stiff building on even ground with a slab of at least 1/6 of the span.",
            "A third of the bottom bars must run through the span and all top bars, see mechanical/C-5106.",
        ),
        sources=(
            gb50007("8.4.14, 8.4.16", "When the pressure may run straight; strips and bars close to the column."),
            aci318("13.2.1, 13.6.2 to 13.6.4", "Width of the strips, static moment and shares."),
            jgj6("6.2.13", "The part of the moment that bending carries."),
        ),
        related=(
            "mechanical/C-5102",
            "mechanical/C-5106",
            "mechanical/C-5404",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)
