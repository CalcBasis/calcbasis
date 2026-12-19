"""mechanical/G-4309 — GB 50017 second-order effect coefficient and choice of analysis method."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4309"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="5.1.6, expressions (5.1.6-1) and (5.1.6-2)",
    note="Second-order effect coefficient: for regular frames θ = ΣN_i·Δu_i/(ΣH_ki·h_i), with ΣN_i the sum of "
    "the column design axial forces of the storey, ΣH_ki the sum of the characteristic horizontal forces at "
    "and above the storey, and Δu_i the first-order storey drift they cause; for other structures "
    "θ = 1/η_cr, with η_cr the ratio of the lowest elastic critical load to the design load. With the largest "
    "θ up to 0.1 first-order analysis may be used; above 0.1 and up to 0.25 second-order P-Δ or direct "
    "analysis should be used; above 0.25 the sway stiffness must be increased or direct analysis used. Method "
    "cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on "
    "2026-12-19.",
)

FRAME_INPUTS = ("vertical_load_sum", "horizontal_force_sum", "storey_drift", "storey_height")


def storey_coefficient(vertical: float, horizontal: float, drift: float, height: float) -> float:
    """θ of (5.1.6-1); forces in one unit, lengths in one unit."""
    return vertical * drift / (horizontal * height)


def _formula(v, ctx):
    given = [n for n in FRAME_INPUTS if v[n] is not None]
    eta = v["critical_load_ratio"]
    if eta is not None and given:
        raise CalcError(
            "invalid_value",
            "Both the storey data and the critical load ratio were entered.",
            hint="Use the storey data for a regular frame, or critical_load_ratio alone for other structures.",
        )
    if eta is not None:
        theta = 1.0 / eta
    elif len(given) == len(FRAME_INPUTS):
        theta = storey_coefficient(
            v["vertical_load_sum"], v["horizontal_force_sum"], v["storey_drift"], v["storey_height"]
        )
    else:
        raise CalcError(
            "invalid_value",
            "The storey data are incomplete.",
            hint="Enter vertical_load_sum, horizontal_force_sum, storey_drift and storey_height together, or "
            "critical_load_ratio alone.",
        )
    if theta <= 0.1:
        ctx.warn("first_order_allowed", "θ ≤ 0.1: first-order elastic analysis may be used.")
    elif theta <= 0.25:
        ctx.warn("second_order_advised", "0.1 < θ ≤ 0.25: use second-order P-Δ elastic analysis or direct analysis.")
    else:
        ctx.warn("stiffen_or_direct", "θ > 0.25: increase the sway stiffness of the structure or use direct analysis.")
    return {"second_order_coefficient": theta, "critical_ratio": 1.0 / theta}


register(
    Calculation(
        id=CALC_ID,
        name="Second-order effect coefficient and analysis method (GB 50017)",
        version="1.0.0",
        summary=(
            "Second-order effect coefficient θ of a storey of a regular frame from the first-order drift, or "
            "of a general structure from its elastic critical load ratio, and the analysis method that "
            "GB 50017 clause 5.1.6 allows for it: first-order, second-order P-Δ, or direct analysis."
        ),
        keywords=(
            "GB 50017 second-order effect coefficient",
            "P-delta analysis method selection",
            "storey stability coefficient drift",
            "first-order or second-order analysis frame",
            "二阶效应系数",
            "二阶 P-Δ 弹性分析",
            "结构分析方法选择",
            "直接分析法 适用条件",
        ),
        inputs=(
            Param(
                "vertical_load_sum",
                "Regular frame: sum of the design axial forces of all columns of the storey.",
                unit="kN",
                symbol="ΣN_i",
                required=False,
                **_POS,
            ),
            Param(
                "horizontal_force_sum",
                "Sum of the characteristic horizontal forces at and above the storey that cause the drift.",
                unit="kN",
                symbol="ΣH_ki",
                required=False,
                **_POS,
            ),
            Param(
                "storey_drift",
                "First-order storey drift under those horizontal forces.",
                unit="mm",
                symbol="Δu_i",
                required=False,
                **_POS,
            ),
            Param("storey_height", "Height of the storey.", unit="mm", symbol="h_i", required=False, **_POS),
            Param(
                "critical_load_ratio",
                "Other structures: lowest elastic critical load of the whole structure divided by the design load.",
                symbol="η_cr",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("second_order_coefficient", "Second-order effect coefficient of the storey.", "1", "θ"),
            Output("critical_ratio", "1/θ.", "1", "1/θ", intermediate=True),
        ),
        formulas=(
            "θ = ΣN_i·Δu_i/(ΣH_ki·h_i)",
            "θ = 1/η_cr",
            "θ ≤ 0.1: first-order analysis",
            "0.1 < θ ≤ 0.25: second-order P-Δ or direct analysis",
            "θ > 0.25: stiffen or direct analysis",
        ),
        assumptions=("The method follows from the largest θ over all storeys; run the check for each storey.",),
        limitations=(
            "The storey expression applies to shear-type structures (frames). Flexural and mixed structures, "
            "such as slender braced bays, use the critical load ratio.",
            "Direct analysis may be used for any value of θ.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4310", "mechanical/G-4311", "mechanical/G-4305", "mechanical/G-4302"),
        formula=_formula,
    )
)
