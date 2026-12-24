"""mechanical/C-7006 — Shear in a pile cap (JGJ 94)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb import SECTION, equivalent_width, gb50007, gb55003, jgj94, not_negative, positive, shear_depth_factor
from ._pile_cap import NET_LOADS, RULES, SCOPE, clamp

CALC_ID = "mechanical/C-7006"


def _formula(v, ctx):
    h0 = v["effective_depth"]
    width = equivalent_width(v, v["cap_width"], CALC_ID)
    ratio = clamp(v["shear_span"] * 1000.0 / h0, 0.25 if v["code"] == "jgj94" else 0.3, 3.0)
    factor = 1.75 / (ratio + 1.0)
    depth = shear_depth_factor(h0)
    capacity = depth * factor * v["tensile_strength"] * width * h0
    use = 100.0 * v["shear_force"] / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("shear_exceeded", f"The shear uses {use:.4g} % of the strength: make the cap thicker.")
    return {
        "utilization": use,
        "capacity": capacity,
        "shear_factor": factor,
        "span_ratio": ratio,
        "depth_factor": depth,
        "equivalent_width": width,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear in a pile cap (JGJ 94)",
        version="1.0.0",
        summary="Shear strength of a pile cap on the sloping section from the column face to the edge of a row of piles, for flat, stepped and sloped caps, to JGJ 94-2008, 5.9.10, and GB 50007-2011, 8.5.21.",
        keywords=(
            "pile cap shear",
            "shear span",
            "one-way shear",
            "sloping section",
            "stepped pile cap",
            "cap height",
            "承台受剪",
            "斜截面受剪",
            "剪跨比",
            "阶形承台",
            "锥形承台",
            "承台剪切",
            "承台厚度",
            "JGJ 94",
            "GB 50007",
        ),
        inputs=(
            positive(
                "shear_force",
                "Sum of the design loads of the piles beyond the section, without the weight of the cap and of the soil on it.",
                "kN",
                "V",
            ),
            positive("cap_width", "Width of the cap across the section, at its foot.", "m", "b_1"),
            not_negative(
                "shear_span",
                "Clear distance from the face of the column or step to the inner edge of the row of piles.",
                "m",
                "a_x",
            ),
            positive("effective_depth", "Effective depth of the cap.", "mm", "h_0"),
            positive("tensile_strength", "Design tensile strength of the concrete (C-1401).", "MPa", "f_t"),
            *SECTION,
            RULES,
        ),
        outputs=(
            Output("utilization", "Shear over strength.", "percent", "η"),
            Output("capacity", "Shear strength.", "kN", "V_R"),
            Output("shear_factor", "Shear factor.", "1", "α"),
            Output("span_ratio", "Shear span over depth, within its limits.", "1", "λ"),
            Output("depth_factor", "Factor for the depth of the section.", "1", "β_hs"),
            Output("equivalent_width", "Width of the equal rectangle.", "m", "b_0"),
        ),
        formulas=(
            "V_R = β_hs·α·f_t·b_0·h_0",
            "α = 1.75/(λ + 1)",
            "λ = a_x/h_0, from 0.25 (gb50007: 0.3) to 3",
            "β_hs = (800/h_0)^0.25, h_0 from 800 to 2000 mm",
            "rectangle: b_0 = b_1",
            "stepped: b_0 = (b_1·(h_0 − h_1) + b_2·h_1)/h_0",
            "sloped: b_0 = (1 − 0.5·h_1/h_0·(1 − b_2/b_1))·b_1",
            "η = V/V_R",
        ),
        assumptions=(
            NET_LOADS,
            "Round piles count as squares with a side of 0.8 times their diameter.",
            "No stirrups. Pile caps are usually made without them.",
        ),
        limitations=(
            SCOPE,
            "With several rows of piles beyond the column check the section to each row, with the loads of the piles beyond that section.",
            "Check both directions, and at each step.",
            "For a cap on two piles see C-7008.",
        ),
        sources=(
            jgj94("5.9.9, 5.9.10", "Shear on the section from the column to the piles."),
            gb50007("8.5.21, 8.2.9, Appendix U", "The same check, the depth factor and the equal rectangle."),
            gb55003("6.2.3", "Requires the shear check at the column, at steps and at each row of piles."),
        ),
        related=(
            "mechanical/C-7003",
            "mechanical/C-7004",
            "mechanical/C-7001",
            "mechanical/C-7008",
        ),
        formula=_formula,
    )
)
