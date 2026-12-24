"""mechanical/R-1405 — Approximate moments and shears of continuous beams and slabs (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._aci import (
    FT,
    SCOPE_CODES,
    aci318,
)

CALC_ID = "mechanical/R-1405"
POSITIVE = {"unrestrained": 11.0, "spandrel": 14.0, "column": 14.0}
OUTER = {"spandrel": 24.0, "column": 16.0}


def _formula(v, ctx):
    dead, live = v["dead_load"], v["live_load"]
    if live > 3.0 * dead * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the live load must not be above 3 times the dead load.",
            hint="Calculate the frame with loads on alternate spans instead.",
        )
    span, other = v["clear_span"], v["next_span"]
    if max(span, other) > 1.2 * min(span, other) * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the longer of two spans side by side must not be more than 20 % longer.",
            hint="Calculate the frame with loads on alternate spans instead.",
        )
    load = v["dead_factor"] * dead + v["live_factor"] * live
    mean = (span + other) / 2.0
    small = v["member"] == "slab" and max(span, other) <= 10.0 * FT / 1000.0 * (1.0 + 1e-9)
    small = small or v["stiff_columns"] == "yes"
    result = {"design_load": load, "mean_span": mean}
    if v["span_place"] == "inner":
        if v["outer_support"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: an inner span has no outer support.",
                hint="Leave outer_support out, or choose span_place end.",
            )
        if v["spans"] < 3:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: with two spans both are end spans.",
                hint="Choose span_place end, or give the real number of spans.",
            )
        positive_part, inner = 16.0, 11.0
        shear = 1.0
    else:
        if v["outer_support"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an end span needs outer_support.",
                hint="Choose unrestrained, spandrel or column.",
            )
        positive_part = POSITIVE[v["outer_support"]]
        inner = 9.0 if v["spans"] == 2 else 10.0
        shear = 1.15
        if v["outer_support"] != "unrestrained":
            outer = 12.0 if small else OUTER[v["outer_support"]]
            result["outer_moment"] = load * span**2 / outer
        result["outer_shear"] = load * span / 2.0
    if small:
        inner = 12.0
    result |= {
        "span_moment": load * span**2 / positive_part,
        "support_moment": load * mean**2 / inner,
        "support_shear": shear * load * span / 2.0,
        "span_divisor": positive_part,
        "support_divisor": inner,
    }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Approximate moments and shears of continuous beams and slabs (ACI 318-95)",
        version="1.0.0",
        summary="Moments and shear forces of a span of a continuous beam or one-way slab from the coefficients of ACI 318-95, 8.3.3, with a check that the coefficients may be used.",
        keywords=(
            "continuous beam",
            "one-way slab",
            "moment coefficients",
            "approximate frame analysis",
            "shear coefficient",
            "clear span",
            "ACI 318",
            "ACI coefficients",
            "美标连续梁",
            "近似弯矩系数",
            "连续板",
            "弯矩系数",
            "剪力系数",
        ),
        inputs=(
            positive(
                "dead_load",
                "Dead load, without load factor. For a slab give the load on a strip 1 m wide.",
                "kN/m",
                "w_D",
            ),
            not_negative("live_load", "Live load, without load factor.", "kN/m", "w_L"),
            positive("clear_span", "Clear span between the faces of the supports.", "m", "l_n"),
            positive("next_span", "Clear span of the longer span beside it.", "m", "l_n2"),
            Param("spans", "Number of spans in the row.", whole=True, unit="1", symbol="n", hard_min=2),
            Param(
                "span_place", "Whether this is an end span or an inner span.", kind="choice", choices=("end", "inner")
            ),
            Param(
                "outer_support",
                "End span only: what holds its outer end. unrestrained: simple support. spandrel: cast with an edge beam or girder. column: cast with a column.",
                kind="choice",
                choices=("unrestrained", "spandrel", "column"),
                required=False,
            ),
            Param("member", "A beam or a slab.", kind="choice", choices=("beam", "slab")),
            Param(
                "stiff_columns",
                "Whether at each end of the span the columns together are more than 8 times as stiff as the beams.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="seldom so",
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
            Output("span_moment", "Largest positive moment in the span.", "kN*m", "M_p"),
            Output("support_moment", "Negative moment at the face of the inner support.", "kN*m", "M_n"),
            Output(
                "outer_moment",
                "Negative moment at the face of the outer support. Not for an unrestrained end or an inner span.",
                "kN*m",
                "M_o",
            ),
            Output("support_shear", "Shear force at the face of the inner support.", "kN", "V_u"),
            Output("outer_shear", "Shear force at the outer support. End spans only.", "kN", "V_o"),
            Output("design_load", "Factored load.", "kN/m", "w_u"),
            Output("mean_span", "Mean of the two clear spans, used at the inner support.", "m", "l_m"),
            Output("span_divisor", "Divisor of the positive moment.", "1", "k_p"),
            Output("support_divisor", "Divisor of the negative moment at the inner support.", "1", "k_n"),
        ),
        formulas=(
            "w_u = γ_D·w_D + γ_L·w_L",
            "M_p = w_u·l_n²/k_p, k_p = 11 or 14 in an end span, 16 in an inner span",
            "M_n = w_u·l_m²/k_n, k_n = 9 with two spans, 10 with more, 11 at an inner span",
            "k_n = 12 for slabs with spans up to 10 ft and for beams between stiff columns",
            "M_o = w_u·l_n²/24 at an edge beam, w_u·l_n²/16 at a column",
            "V_u = 1.15·w_u·l_n/2 in an end span, w_u·l_n/2 in an inner span",
            "l_m = (l_n + l_n2)/2",
        ),
        assumptions=(
            "The load is spread evenly over all spans.",
            "The members have the same section along their length.",
        ),
        limitations=(
            SCOPE_CODES,
            "For at least two spans that differ by at most 20 %, with a live load up to 3 times the dead load. Otherwise analyse the frame.",
            "The moments cover the unfavourable places of the live load, so they are not in balance with each other. Do not reduce them by redistribution.",
        ),
        sources=(
            aci318("8.3.3", "Coefficients and their conditions."),
            aci318("9.2.1", "Load factors."),
        ),
        related=(
            "mechanical/R-1406",
            "mechanical/R-1407",
            "mechanical/R-3006",
        ),
        formula=_formula,
    )
)
