"""mechanical/R-1501 — Beam over a lost column: beam, cable and cantilever action (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    BARS,
    CONCRETE_GRADE,
    SCOPE,
    above_c50,
    gb50010,
    jgj3,
    statics,
)

CALC_ID = "mechanical/R-1501"
FCK = {
    "C20": 13.4,
    "C25": 16.7,
    "C30": 20.1,
    "C35": 23.4,
    "C40": 26.8,
    "C45": 29.6,
    "C50": 32.4,
    "C55": 35.5,
    "C60": 38.5,
    "C65": 41.5,
    "C70": 44.5,
    "C75": 47.4,
    "C80": 50.2,
}  # Table 4.1.3-1
FSTK = {"HPB300": (420.0, 0.10), "HRB400": (540.0, 0.075), "HRB500": (630.0, 0.075)}  # f_stk, δ_gt


def _formula(v, ctx):
    first, second, q, force = v["span_1"], v["span_2"], v["line_load"], v["column_force"]
    b, h0, factor = v["width"], v["effective_depth"], v["dynamic_factor"]
    crushed = above_c50(v["concrete"], 1.0, 0.94) * FCK[v["concrete"]]
    strength, stretch = FSTK[v["steel"]]

    def capacity(area, place):
        x = area * strength / (crushed * b)
        if x > 0.55 * h0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the {place} bars are too many for this section. The concrete would crush first.",
                hint="Take a larger section or count fewer bars.",
            )
        return area * strength * (h0 - x / 2.0) / 1e6

    top = capacity(v["top_bars"], "top")
    if v["lost_column"] == "corner":
        if second is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a corner beam has no span_2.",
                hint="Leave span_2 out, or choose lost_column inner.",
            )
        need = factor * (q * first**2 / 2.0 + force * first)
        use = 100.0 * need / top
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "cantilever_too_weak",
                "The beam cannot hold as a cantilever. Add top bars or a bracing wall or truss above.",
            )
        return {"utilization": use, "cantilever_utilization": use, "cantilever_moment": need, "top_strength": top}
    if second is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: span_2 is missing.",
            hint="Give the span on the other side of the lost column.",
        )
    whole = first + second
    left = q * whole / 2.0 + force * second / whole
    right = q * whole / 2.0 + force * first / whole
    middle = left * first - q * first**2 / 2.0
    if left < q * first:
        most = left**2 / (2.0 * q)
    elif right < q * second:
        most = right**2 / (2.0 * q)
    else:
        most = middle
    bottom = capacity(v["bottom_bars"], "bottom")
    beam = 100.0 * factor * most / (top + bottom)
    sag = v["sag"]
    along = factor * middle / sag
    pull = math.hypot(along, factor * max(left, right))
    area = 1000.0 * pull / strength
    cable = 100.0 * area / v["tie_bars"] if v["tie_bars"] > 0.0 else None
    strain = (math.hypot(first, sag) + math.hypot(second, sag)) / whole - 1.0
    use = beam if cable is None else min(beam, cable)
    if strain > stretch:
        ctx.warn(
            "bars_break",
            f"At this sag the bars stretch by {100.0 * strain:.3g} %, more than the {100.0 * stretch:.3g} % they can take. Use a smaller sag.",
        )
        use = beam
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "collapse_not_stopped",
            "Neither beam action nor cable action carries the load. Add continuous bars or a second load path.",
        )
    result = {
        "utilization": use,
        "beam_utilization": beam,
        "beam_moment": factor * most,
        "top_strength": top,
        "bottom_strength": bottom,
        "cable_force": pull,
        "cable_steel": area,
        "cable_strain": 100.0 * strain,
    }
    if cable is not None:
        result["cable_utilization"] = cable
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam over a lost column: beam, cable and cantilever action (GB/T 50010)",
        version="1.0.0",
        summary="Checks if the beam of a frame can bridge a column that was destroyed: as one long beam, as a cable of its continuous bars, or as a cantilever at a corner, with the strengths that GB/T 50010 allows for progressive collapse.",
        keywords=(
            "progressive collapse",
            "column removal",
            "tie member method",
            "catenary action",
            "alternate load path",
            "robustness",
            "抗连续倒塌",
            "拉结构件法",
            "拆除构件法",
            "悬索",
            "梁拉结模型",
            "中柱失效",
            "GB 50010",
        ),
        inputs=(
            Param(
                "lost_column",
                "inner: the column between two spans is gone. corner: the column at the free end of one span is gone.",
                kind="choice",
                choices=("inner", "corner"),
                default="inner",
                default_reason="column between two spans",
            ),
            positive("span_1", "Span from the lost column to the next one.", "m", "l_1"),
            positive("span_2", "Span on its other side.", "m", "l_2", False),
            positive("line_load", "Load on the beam in the accidental state, without the dynamic factor.", "kN/m", "q"),
            zero(
                "column_force", "Force that the column above puts on this beam.", "kN", "P", "each floor carries itself"
            ),
            Param(
                "dynamic_factor",
                "Factor for the sudden loss.",
                unit="1",
                symbol="η_d",
                default=2.0,
                default_reason="beams next to the lost column (JGJ 3, 3.12.4)",
                hard_min=1.0,
                hard_max=2.0,
            ),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("effective_depth", "Effective depth, for top and bottom bars alike.", "mm", "h_0"),
            positive("top_bars", "Top bars over the next columns, well anchored.", "mm**2", "A_t"),
            not_negative("bottom_bars", "Bottom bars that run through the lost column.", "mm**2", "A_b"),
            zero(
                "tie_bars",
                "Bars that run through both spans and are anchored beyond them, for cable action.",
                "mm**2",
                "A_c",
                "no cable action",
            ),
            Param(
                "sag",
                "Sag at the lost column at which the cable is checked.",
                unit="m",
                symbol="Δ",
                default=0.6,
                default_reason="a tenth of a 6 m span",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            CONCRETE_GRADE,
            BARS,
        ),
        outputs=(
            Output("utilization", "Best of the load paths.", "percent", "η"),
            Output("beam_utilization", "Beam action.", "percent", "η_b"),
            Output("cable_utilization", "Cable action.", "percent", "η_c"),
            Output("cantilever_utilization", "Cantilever action.", "percent", "η_k"),
            Output("beam_moment", "Moment that top and bottom bars must carry together.", "kN*m", "M_0"),
            Output("cantilever_moment", "Moment at the fixed end of the cantilever.", "kN*m", "M_k"),
            Output("top_strength", "Bending strength with the top bars.", "kN*m", "M_t"),
            Output("bottom_strength", "Bending strength with the bottom bars.", "kN*m", "M_b"),
            Output("cable_force", "Largest pull in the cable.", "kN", "T"),
            Output("cable_steel", "Bars that the cable needs.", "mm**2", "A_n"),
            Output("cable_strain", "Mean stretch of the bars at this sag.", "percent", "ε"),
        ),
        formulas=(
            "M_t, M_b = A·f_stk·(h_0 − x/2), x = A·f_stk/(α_1·f_ck·b)",
            "η_b = M_0/(M_t + M_b), M_0 = η_d times the largest moment of a simple beam of span l_1 + l_2 with q and P",
            "η_k = M_k/M_t, M_k = η_d·(q·l_1²/2 + P·l_1)",
            "H = η_d·M_x/Δ, M_x = l_1·l_2/2·q + P·l_1·l_2/(l_1 + l_2)",
            "T = √(H² + V²), V = largest η_d·support force, A_n = T/f_stk",
            "ε = [√(l_1² + Δ²) + √(l_2² + Δ²)]/(l_1 + l_2) − 1",
        ),
        assumptions=(
            "Top bars over both next columns are the same. Hinges form there and near the lost column.",
            "The concrete has its characteristic strength f_ck and the bars their ultimate strength f_stk, as 3.6.3 says.",
            "Cable action needs neighbours that can take the pull T.",
        ),
        limitations=(
            SCOPE,
            "The code names the three models in 3.6.2 but gives no formulas. The formulas here are statics.",
            "The dynamic factor for cable action can be lower than for beam action. The same one is used, which is safe.",
            "Shear, the joints and the pull on the rest of the frame are separate checks.",
            "The code sets no sag limit. Choose one that the joints can turn, and see that the bars do not break.",
        ),
        sources=(
            gb50010(
                "3.6.1 to 3.6.3, Tables 4.1.3-1, 4.2.2-1 and 4.2.4",
                "Models against progressive collapse and the strengths for it.",
            ),
            jgj3("3.12.4", "Dynamic factor."),
            statics,
        ),
        related=(
            "mechanical/R-1502",
            "mechanical/R-1503",
            "mechanical/R-2002",
        ),
        formula=_formula,
    )
)
