"""mechanical/G-4305 — elastic critical load factor α_cr of a storey, EN 1993-1-1 clause 5.2.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4305"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="5.2.1 (2005 edition)",
    note="First-order analysis may be used when α_cr ≥ 10 for elastic analysis or α_cr ≥ 15 for plastic "
    "analysis. For portal frames with shallow roof slopes and beam-and-column plane frames, "
    "α_cr = (H_Ed/V_Ed)·(h/δ_H,Ed) for each storey. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)

LIMITS = {"elastic": 10.0, "plastic": 15.0}


def _formula(v, ctx):
    if v["analysis"] not in LIMITS:
        raise CalcError("invalid_value", "analysis must be elastic or plastic.", hint="Use 'elastic' or 'plastic'.")
    limit = LIMITS[v["analysis"]]
    alpha = (v["horizontal_load"] / v["vertical_load"]) * (v["storey_height"] * 1000.0 / v["storey_drift"])
    out = {"alpha_cr": alpha, "limit": limit, "ratio": limit / alpha}
    if alpha < 3.0:
        ctx.warn(
            "second_order_analysis_needed",
            f"α_cr = {alpha:.2f} is below 3: a full second-order analysis is needed; the simple amplification "
            "does not apply.",
        )
    elif alpha < limit:
        out["amplification"] = 1.0 / (1.0 - 1.0 / alpha)
        ctx.warn(
            "second_order_effects_needed",
            f"α_cr = {alpha:.2f} is below {limit:.0f}: second-order effects have to be included, for example "
            "by amplifying the sway effects (G-4306).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Elastic critical load factor α_cr of a storey (EN 1993-1-1 5.2.1)",
        version="1.0.0",
        summary=(
            "Factor by which the design loading would have to be increased to cause elastic sway instability "
            "of a storey, from the approximate expression of EN 1993-1-1 clause 5.2.1: "
            "α_cr = (H_Ed/V_Ed)·(h/δ_H,Ed). At 10 or more (15 for plastic analysis) a first-order analysis is "
            "enough."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "alpha_cr",
            "elastic critical load factor",
            "sway stability",
            "second-order effects",
            "5.2.1",
            "first-order analysis limit",
            "欧标",
            "弹性临界荷载系数",
            "二阶效应判别",
            "侧移框架",
            "一阶分析",
        ),
        inputs=(
            Param(
                "horizontal_load",
                "Total design horizontal load at the bottom of the storey, including equivalent imperfection forces.",
                unit="kN",
                symbol="H_Ed",
                **_POS,
            ),
            Param(
                "vertical_load",
                "Total design vertical load at the bottom of the storey.",
                unit="kN",
                symbol="V_Ed",
                **_POS,
            ),
            Param("storey_height", "Storey height.", unit="m", symbol="h", **_POS),
            Param(
                "storey_drift",
                "Horizontal displacement of the top of the storey relative to its bottom under the design loads.",
                unit="mm",
                symbol="δ_H,Ed",
                **_POS,
            ),
            Param("analysis", "Global analysis: elastic or plastic.", kind="choice", choices=("elastic", "plastic")),
        ),
        outputs=(
            Output("alpha_cr", "Elastic critical load factor of the storey.", "1", "α_cr"),
            Output("ratio", "Limit divided by α_cr; at 1.0 or less first-order analysis may be used.", "1"),
            Output("limit", "10 for elastic analysis, 15 for plastic analysis.", "1", intermediate=True),
            Output(
                "amplification",
                "1/(1 − 1/α_cr) for sway effects, when 3 ≤ α_cr below the limit.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "α_cr = (H_Ed/V_Ed)·(h/δ_H,Ed)",
            "α_cr ≥ 10 (elastic analysis);   α_cr ≥ 15 (plastic analysis)",
        ),
        assumptions=(
            "Beam-and-column plane frame, or portal frame with a roof slope not steeper than about 1:2 (26°).",
            "The axial compression in the beams or rafters is not significant.",
        ),
        limitations=(
            "Check every storey; the smallest α_cr governs.",
            "Limits are the recommended ones; the National Annex may differ.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4306", "mechanical/G-4307", "mechanical/G-4302"),
        formula=_formula,
    )
)
