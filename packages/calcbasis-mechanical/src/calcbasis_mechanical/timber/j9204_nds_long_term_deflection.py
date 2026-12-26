"""mechanical/J-9204 — long-term deflection of wood members (NDS)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NDS_SCOPE, nds2024, scope_error

CALC_ID = "mechanical/J-9204"


# K_cr in dry and wet service, 3.5.2; None where the code gives no value
_CREEP = {
    "seasoned_lumber": (1.5, 2.0),
    "unseasoned_lumber": (2.0, 2.0),
    "glulam": (1.5, 2.0),
    "i_joist": (1.5, None),
    "composite_lumber": (1.5, None),
    "wood_panels": (2.0, None),
    "clt": (2.0, None),
}


def _formula(v, ctx):
    factor = _CREEP[v["product"]][v["moisture"] == "wet"]
    if factor is None:
        raise scope_error(CALC_ID, "the code gives K_cr for this product in dry service only.", "Keep it dry.")
    total = factor * v["long_deflection"] + v["short_deflection"]
    allowed = 1000.0 * (v["span"] or 0.0) / v["limit_ratio"]
    use = total / allowed if allowed else 0.0
    if use > 1.0 + 1e-9:
        ctx.warn("too_much_deflection", "The deflection with creep passes the limit.")
    return {
        "total_deflection": total,
        "creep_factor": factor,
        "immediate_deflection": v["long_deflection"] + v["short_deflection"],
        "allowed_deflection": allowed,
        "utilization": use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Long-term deflection of wood members (NDS)",
        version="1.0.0",
        summary="Total deflection of a wood member with creep under the long-term load, by product and moisture, compared with a limit such as L/240.",
        keywords=(
            "creep",
            "long-term deflection",
            "Kcr",
            "time dependent deformation",
            "deflection limit",
            "L/240",
            "L/360",
            "徐变",
            "长期挠度",
            "蠕变系数",
            "挠度限值",
            "NDS",
            "NDS 2024",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            Param(
                "long_deflection",
                "Immediate deflection under the long-term part of the load, such as dead load.",
                unit="mm",
                symbol="Δ_LT",
                hard_min=0.0,
            ),
            Param(
                "short_deflection",
                "Deflection under the short-term or normal part of the load.",
                unit="mm",
                symbol="Δ_ST",
                hard_min=0.0,
            ),
            Param(
                "product",
                "seasoned_lumber: lumber that was dry when it was built in. wood_panels: wood structural panels.",
                kind="choice",
                choices=(
                    "seasoned_lumber",
                    "unseasoned_lumber",
                    "glulam",
                    "i_joist",
                    "composite_lumber",
                    "wood_panels",
                    "clt",
                ),
            ),
            Param(
                "moisture",
                "dry or wet service. Unseasoned lumber has one factor for both.",
                kind="choice",
                choices=("dry", "wet"),
                required=False,
                default="dry",
                default_reason="inside a building",
            ),
            Param(
                "span",
                "Span. Needed for the comparison with a limit.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit_ratio",
                "Span over the largest deflection that you accept.",
                symbol="L/Δ_max",
                required=False,
                default=240.0,
                default_reason="common limit for the total load",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_deflection", "Deflection with creep.", "mm", "Δ_T"),
            Output("creep_factor", "Factor on the long-term part.", "1", "K_cr"),
            Output("immediate_deflection", "Deflection without creep.", "mm", "Δ_i"),
            Output("allowed_deflection", "Largest deflection that you accept. 0 without a span.", "mm", "Δ_max"),
            Output("utilization", "Deflection with creep over the limit. 0 without a span.", "1", "U"),
        ),
        formulas=(
            "Δ_T = K_cr·Δ_LT + Δ_ST",
            "K_cr = 1.5: seasoned lumber, glulam, I-joists and composite lumber in dry service",
            "K_cr = 2: wet glulam, dry wood panels, unseasoned lumber, wet lumber, CLT in dry service",
            "U = Δ_T/(L/n)",
        ),
        assumptions=(
            "Both deflections come from an elastic calculation with the average modulus of elasticity and the shear deformation where it matters.",
        ),
        limitations=(
            NDS_SCOPE,
            "The NDS sets no limits on deflection; take them from the building code or from the owner. The value of 240 is only a common choice.",
            "Slip in the connections and drying shrinkage come on top.",
            "Camber may be taken off the deflection by hand.",
        ),
        sources=(nds2024("3.5.2", "Long-term loading and the time dependent deformation factor."),),
        related=(
            "mechanical/J-6701",
            "mechanical/J-6708",
            "mechanical/J-6706",
            "mechanical/J-6410",
        ),
        formula=_formula,
    )
)
