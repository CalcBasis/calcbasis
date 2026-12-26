"""mechanical/J-8303 — deflection of cross-laminated timber (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, LAYERS, cross_laminated, gb50005

CALC_ID = "mechanical/J-8303"


def _formula(v, ctx):
    depth, stiffness, _ = cross_laminated(CALC_ID, v)
    span, load = 1000.0 * v["span"], v["load"] / 1000.0
    sag = 5.0 * load * span**4 / (384.0 * stiffness)
    limit = span / v["limit_ratio"]
    longest = (384.0 * stiffness / (5.0 * load * v["limit_ratio"])) ** (1.0 / 3.0)
    if span <= 10.0 * depth:
        ctx.warn("short_span", "At spans up to 10 depths the shear in the cross layers adds to the deflection.")
    if sag > limit * (1.0 + 1e-9):
        ctx.warn("too_soft", "The deflection is above its limit.")
    return {
        "deflection": sag,
        "utilization": sag / limit,
        "stiffness": stiffness / 1e6,
        "longest_span": longest / 1000.0,
        "panel_depth": depth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of cross-laminated timber (GB 50005)",
        version="1.0.0",
        summary="Deflection of a cross-laminated floor or roof panel under an even load against its limit, and the longest span that keeps the limit.",
        keywords=(
            "deflection",
            "floor panel",
            "span",
            "挠度",
            "楼板",
            "跨度",
            "GB 50005",
            "cross-laminated timber",
            "CLT",
            "timber",
            "正交胶合木",
            "木结构",
        ),
        inputs=(
            LAYERS,
            Param(
                "load",
                "Even load per area for the deflection.",
                unit="kN/m**2",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("span", "Span of the panel.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "limit_ratio",
                "Span over the largest deflection.",
                symbol="l/w",
                required=False,
                default=250.0,
                default_reason="floors in Table 4.3.15",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("deflection", "Deflection in the middle.", "mm", "w"),
            Output("utilization", "Deflection over its limit.", "1", "U"),
            Output("stiffness", "Bending stiffness of a strip of 1 m.", "kN*m**2", "EI"),
            Output("longest_span", "Longest span that keeps the limit.", "m", "l_m"),
            Output("panel_depth", "Depth of the panel.", "mm", "h"),
        ),
        formulas=(
            "w = 5·q·b·l⁴/(384·EI)",
            "EI = Σ(E_i·I_i + E_i·A_i·e_i²), layers along the span only",
            "w ≤ l/250",
        ),
        assumptions=(
            "A simple span under an even load.",
            "The layup is symmetrical.",
        ),
        limitations=(
            GB_SCOPE,
            "Shear and creep are left out. Creep can double the deflection from permanent load.",
            "The standard takes the design load in this equation; for a check against l/250 the characteristic load is usual.",
        ),
        sources=(gb50005("G.0.7, G.0.3, Table 4.3.15", "Equation G.0.7."),),
        related=(
            "mechanical/J-8301",
            "mechanical/J-8302",
            "mechanical/J-9202",
        ),
        formula=_formula,
    )
)
