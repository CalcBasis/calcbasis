"""mechanical/J-6002 — timber column under axial compression (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_E_K, GB_SCOPE, GB_WOOD, gb50005, gb_column_factor, missing, scope_error

CALC_ID = "mechanical/J-6002"


def _formula(v, ctx):
    width = v["width"]
    if v["section"] == "circle":
        area, radii = math.pi * width**2 / 4.0, (width / 4.0, width / 4.0)
    else:
        if v["depth"] is None:
            raise missing(CALC_ID, "a rectangle needs depth.", "Give the depth of the section.")
        area, radii = width * v["depth"], (v["depth"] / math.sqrt(12.0), width / math.sqrt(12.0))
    net = area if v["net_area"] is None else v["net_area"]
    if net > area * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the net area is larger than the section.", "Check net_area.")
    if v["notch"] == "edges" and v["net_area"] is None:
        raise missing(CALC_ID, "notches on the edges need net_area.", "Give the area that is left.")
    counted = {"none": area, "inside": 0.9 * area, "edges": net}[v["notch"]]
    slender = [
        1000.0 * v[name] / radius
        for name, radius in zip(("effective_length_depth", "effective_length_width"), radii, strict=True)
    ]
    factors = [gb_column_factor(CALC_ID, v, x) for x in slender]
    strong = v["compressive_strength"] * net / 1000.0
    stable = v["compressive_strength"] * min(factors) * counted / 1000.0
    use = v["force"] / min(strong, stable)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The column is not strong enough.")
    if max(slender) > 120.0:
        ctx.warn("slender", "The slenderness is above 120, the limit for main members. Others may go to 150 or 200.")
    return {
        "utilization": use,
        "strength_utilization": v["force"] / strong,
        "stability_utilization": v["force"] / stable,
        "factor_depth": factors[0],
        "factor_width": factors[1],
        "slenderness": max(slender),
        "capacity": min(strong, stable),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber column under axial compression (GB 50005)",
        version="1.0.0",
        summary="Strength and buckling of a rectangular or round timber column with the stability factor φ for both axes.",
        keywords=(
            "timber column",
            "buckling",
            "stability factor",
            "post",
            "木柱",
            "稳定系数",
            "轴心受压",
            "原木柱",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            GB_WOOD,
            Param("force", "Design compressive force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "section",
                "rectangle, or circle for a log with its mean diameter.",
                kind="choice",
                choices=("rectangle", "circle"),
                required=False,
                default="rectangle",
                default_reason="a sawn or glued column",
            ),
            Param(
                "width",
                "Width of the rectangle, or diameter of the circle.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the rectangle.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_length_depth",
                "Effective length for buckling in the direction of the depth, from mechanical/J-6003. For a circle the larger of the two counts.",
                unit="m",
                symbol="l_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_length_width",
                "Effective length for buckling in the direction of the width.",
                unit="m",
                symbol="l_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength along the grain, with its adjustments.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "net_area",
                "Net area at notches or holes. Without it the section is full.",
                unit="mm**2",
                symbol="A_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "notch",
                "none: also for bolt holes. inside: the notch does not touch an edge. edges: equal notches on two opposite edges.",
                kind="choice",
                choices=("none", "inside", "edges"),
                required=False,
                default="none",
                default_reason="a column without notches",
            ),
            Param(
                "compressive_strength_k",
                "Characteristic compressive strength from Annex E. Needed for dimension lumber and glulam.",
                unit="MPa",
                symbol="f_ck",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GB_E_K,
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("strength_utilization", "Utilization of the net section.", "1", "U_s"),
            Output("stability_utilization", "Utilization for buckling.", "1", "U_b"),
            Output("factor_depth", "Stability factor in the direction of the depth.", "1", "φ_x"),
            Output("factor_width", "Stability factor in the direction of the width.", "1", "φ_y"),
            Output("slenderness", "Larger slenderness ratio.", "1", "λ"),
            Output("capacity", "Largest design force.", "kN", "N_u"),
        ),
        formulas=(
            "N/A_n ≤ f_c, N/(φ·A_0) ≤ f_c",
            "λ = l_0/i, λ_c = c_c·√(β·E_k/f_ck)",
            "λ > λ_c: φ = a_c·π²·β·E_k/(λ²·f_ck)",
            "λ ≤ λ_c: φ = 1/(1 + λ²·f_ck/(b_c·π²·β·E_k))",
            "A_0 = A, 0.9·A (notch inside), A_n (notches on both edges)",
        ),
        assumptions=(
            "The force acts in the centre.",
            "The stability factor is the smaller one of the two directions.",
        ),
        limitations=(
            GB_SCOPE,
            "Take the strength from mechanical/J-5001, J-5004 or J-5005 and adjust it with mechanical/J-5002.",
            "A notch on one edge only shifts the force: use mechanical/J-6202.",
            "Tapered columns need the effective side of 5.1.6.",
        ),
        sources=(gb50005("5.1.2, 5.1.3, 5.1.4, Table 5.1.4", "Equations 5.1.2-1 to 5.1.4-4."),),
        related=(
            "mechanical/J-6003",
            "mechanical/J-5001",
            "mechanical/J-5002",
            "mechanical/J-6202",
        ),
        formula=_formula,
    )
)
