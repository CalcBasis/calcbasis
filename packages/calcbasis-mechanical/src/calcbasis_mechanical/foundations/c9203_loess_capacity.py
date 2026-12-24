"""mechanical/C-9203 — Bearing capacity of loess, corrected for width and depth (GB 50025)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50025, not_negative, positive

CALC_ID = "mechanical/C-9203"
SCOPE = "Follows GB 50025-2018. Test the soil on site; the coefficients change with depth and place."


def _formula(v, ctx):
    soil, water = v["soil"], v["water_content"]
    ratio, index = v["void_ratio"], v["liquidity_index"]
    if soil == "collapsible":
        if water is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: collapsible loess needs water_content.",
                hint="The factors change at 24 %.",
            )
        eta_b, eta_d = (0.20, 1.25) if water <= 24.0 * (1.0 + 1e-9) else (0.0, 1.10)
    elif soil == "recent":
        eta_b, eta_d = 0.0, 1.0
    else:
        if ratio is None or index is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: saturated loess needs void_ratio and liquidity_index.",
                hint="The factors change at 0.85 and at 1.00.",
            )
        if ratio >= 1.0 - 1e-9 and index >= 1.0 - 1e-9:
            eta_b, eta_d = 0.0, 1.0
        elif ratio >= 0.85 - 1e-9 or index >= 0.85 - 1e-9:
            eta_b, eta_d = 0.0, 1.10
        else:
            eta_b, eta_d = 0.20, 1.25
    b, depth = min(max(v["width"], 3.0), 6.0), v["depth"]
    from_width = eta_b * v["unit_weight_below"] * (b - 3.0)
    from_depth = eta_d * v["unit_weight_above"] * max(depth - 1.5, 0.0)
    capacity = v["soil_capacity"] + from_width + from_depth
    result = {
        "corrected_capacity": capacity,
        "width_factor": eta_b,
        "depth_factor": eta_d,
        "width_part": from_width,
        "depth_part": from_depth,
        "counted_width": b,
    }
    if v["pressure"] is not None:
        result["utilization"] = 100.0 * v["pressure"] / capacity
        if v["pressure"] > capacity * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The pressure of {v['pressure']:.4g} kPa is above {capacity:.4g} kPa.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bearing capacity of loess, corrected for width and depth (GB 50025)",
        version="1.0.0",
        summary="Characteristic bearing capacity of collapsible, recent or saturated loess, corrected for the width and the depth of the footing, to GB 50025-2018, 5.6.5.",
        keywords=(
            "黄土地基承载力",
            "黄土地基上的基础",
            "loess footing pressure",
            "loess",
            "collapsible soil",
            "bearing capacity",
            "width correction",
            "depth correction",
            "footing",
            "湿陷性黄土",
            "地基承载力",
            "深宽修正",
            "承载力修正系数",
            "饱和黄土",
            "新近堆积黄土",
            "GB 50025",
        ),
        inputs=(
            Param(
                "soil",
                "collapsible: collapsible loess of the late Pleistocene (Q3) or early Holocene (Q4-1). recent: recent loess (Q4-2). saturated: Q3 or Q4-1 loess with a plasticity index above 10 and at least 80 % of its pores full of water.",
                kind="choice",
                choices=("collapsible", "recent", "saturated"),
            ),
            positive(
                "soil_capacity", "Characteristic capacity f_ak for a width of 3 m and a depth of 1.5 m.", "kPa", "f_ak"
            ),
            positive("width", "Width of the base.", "m", "b"),
            positive(
                "depth",
                "Depth of the base below the ground outside. Inside a building with single footings count from the floor.",
                "m",
                "d",
            ),
            positive(
                "unit_weight_below",
                "Unit weight of the soil below the base; below water the effective one.",
                "kN/m**3",
                "γ",
            ),
            positive(
                "unit_weight_above",
                "Mean unit weight of the soil above the base; below water the effective one.",
                "kN/m**3",
                "γ_m",
            ),
            Param(
                "water_content",
                "Water content, for collapsible loess.",
                unit="percent",
                symbol="w",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            positive("void_ratio", "Void ratio, for saturated loess.", "1", "e", False),
            not_negative(
                "liquidity_index", "Liquidity index, for saturated loess. Zero for a hard soil.", "1", "I_L", False
            ),
            positive("pressure", "Mean pressure below the base for the check.", "kPa", "p_k", False),
        ),
        outputs=(
            Output("corrected_capacity", "Corrected characteristic capacity.", "kPa", "f_a"),
            Output("utilization", "Pressure over that capacity.", "percent", "η"),
            Output("width_factor", "Factor for the width.", "1", "η_b"),
            Output("depth_factor", "Factor for the depth.", "1", "η_d"),
            Output("width_part", "Gain from the width.", "kPa", "Δ_b"),
            Output("depth_part", "Gain from the depth.", "kPa", "Δ_d"),
            Output("counted_width", "Width in the formula, from 3 to 6 m.", "m", "b_c"),
        ),
        formulas=(
            "f_a = f_ak + η_b·γ·(b_c − 3 m) + η_d·γ_m·(d − 1.5 m)",
            "b_c = b, from 3 m to 6 m",
            "Δ_b = η_b·γ·(b_c − 3 m), Δ_d = η_d·γ_m·(d − 1.5 m), d ≥ 1.5 m",
            "η = p_k/f_a",
        ),
        assumptions=(
            "The first 1.5 m of depth give no gain, unlike the 0.5 m of GB 50007.",
            "Where the text of the table leaves the choice open, both limits of 1.00 must be reached for the lowest factors.",
        ),
        limitations=(
            SCOPE,
            "Capacity is only one part of the check. Collapse on wetting often governs (C-9201, C-9202).",
            "The edge pressure may reach 1.2·f_a (C-2001).",
            "For fill that is placed after the building, count the depth from the natural ground.",
        ),
        sources=(gb50025("5.6.5 and Table 5.6.5", "Correction for width and depth."),),
        related=(
            "mechanical/C-9201",
            "mechanical/C-9202",
            "mechanical/C-2101",
        ),
        formula=_formula,
    )
)
