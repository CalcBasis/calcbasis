"""mechanical/C-1403 — Reinforcement of a rectangular section in bending (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, SCOPE_CONCRETE, STEEL, STRAIN_WORDS, gb50010, limit_depth, stress_block, weak_concrete
from ._gb import positive

CALC_ID = "mechanical/C-1403"


def _formula(v, ctx):
    grade, steel = v["concrete"], v["steel"]
    fc, ft, _ = CONCRETE[grade]
    fy = STEEL[steel][1]
    b, h, moment = v["width"], v["height"], v["moment"] * 1e6
    h0 = h - v["tension_cover"]
    if h0 <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tension_cover must be below height.",
            hint="It is the distance from the edge to the centre of the bars.",
        )
    alpha, _ = stress_block(grade)
    limit = limit_depth(grade, steel)
    block = alpha * fc * b
    largest = block * h0**2 * limit * (1.0 - 0.5 * limit)
    top = v["compression_cover"]
    extra = 0.0
    if moment <= largest * (1.0 + 1e-12):
        x = h0 * (1.0 - math.sqrt(max(1.0 - 2.0 * moment / (block * h0**2), 0.0)))
        by_moment = block * x / fy
    else:
        if top is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the moment is above {largest / 1e6:.4g} kN·m, the most without compression steel.",
                hint="Make the section deeper or wider, use stronger concrete, or give compression_cover to add compression steel.",
            )
        x = limit * h0
        if x < 2.0 * top or top >= h0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the compression steel is too deep to yield (6.2.10-4 needs a stress block of {2.0 * top:.4g} mm).",
                hint="Reduce compression_cover or make the section deeper.",
            )
        extra = (moment - largest) / (fy * (h0 - top))
        by_moment = block * x / fy + extra
        ctx.warn(
            "compression_steel",
            "The concrete alone cannot carry the moment. A deeper section is often cheaper than steel on both sides.",
        )
    if v["member"] == "slab_on_ground":
        share = 0.15
    elif v["member"] == "slab" and steel != "HPB300":
        share = max(0.15, 45.0 * ft / fy)
    else:
        share = max(0.20, 45.0 * ft / fy)
    least = share / 100.0 * b * h
    if by_moment < least:
        ctx.warn("minimum_steel_governs", f"The smallest reinforcement of {share:.3g} % decides, not the moment.")
    weak_concrete(grade, steel, ctx)
    return {
        "tension_steel": max(by_moment, least),
        "compression_steel": extra,
        "steel_by_moment": by_moment,
        "minimum_steel": least,
        "minimum_ratio": share,
        "block_depth": x,
        "relative_depth": x / h0,
        "limit_depth": limit,
        "singly_moment": largest / 1e6,
        "effective_depth": h0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforcement of a rectangular section in bending (GB/T 50010)",
        version="1.0.0",
        summary="Tension steel of a rectangular section for a bending moment, compression steel if the concrete alone is not enough, the smallest steel area and the largest moment without compression steel.",
        keywords=(
            "bending reinforcement",
            "rebar area for moment",
            "flexural design",
            "singly reinforced",
            "doubly reinforced",
            "minimum reinforcement",
            "受弯配筋",
            "正截面受弯",
            "单筋矩形截面",
            "双筋矩形截面",
            "最小配筋率",
            "GB 50010",
        ),
        inputs=(
            positive("moment", "Design bending moment, with the load factors.", "kN*m", "M"),
            positive("width", "Width of the section. Take 1000 mm for a strip of a slab.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            positive(
                "tension_cover", "Distance from the tension edge to the centre of the tension steel.", "mm", "a_s"
            ),
            Param("concrete", "Strength grade of the concrete.", kind="choice", choices=tuple(CONCRETE)),
            Param(
                "steel",
                "Grade of the bars. HRB400 also stands for HRBF400 and RRB400, HRB500 for HRBF500.",
                kind="choice",
                choices=tuple(STEEL),
            ),
            Param(
                "member",
                "Kind of member, for the smallest reinforcement.",
                kind="choice",
                choices=("slab_on_ground", "slab", "beam"),
                default="slab_on_ground",
                default_reason="footings and rafts are slabs that lie on the ground (8.5.2)",
            ),
            positive(
                "compression_cover",
                "Distance from the compression edge to the centre of the compression steel. Give it to allow compression steel.",
                "mm",
                "a'_s",
                False,
            ),
        ),
        outputs=(
            Output("tension_steel", "Area of tension steel that is needed.", "mm**2", "A_s"),
            Output(
                "compression_steel",
                "Area of compression steel that is needed; 0 if the concrete is enough.",
                "mm**2",
                "A'_s",
            ),
            Output("steel_by_moment", "Tension steel for the moment alone.", "mm**2", "A_M"),
            Output("minimum_steel", "Smallest area of tension steel.", "mm**2", "A_min"),
            Output("minimum_ratio", "Smallest steel ratio of the whole section.", "percent", "ρ_min"),
            Output("block_depth", "Depth of the rectangular stress block.", "mm", "x"),
            Output("relative_depth", "Depth of the stress block over the effective depth.", "1", "ξ"),
            Output("limit_depth", "Largest relative depth for which the tension steel yields.", "1", "ξ_b"),
            Output("singly_moment", "Largest moment without compression steel.", "kN*m", "M_1"),
            Output("effective_depth", "Distance from the compression edge to the tension steel.", "mm", "h_0"),
        ),
        formulas=(
            "h_0 = h − a_s, M_1 = α_1·f_c·b·h_0²·ξ_b·(1 − 0.5·ξ_b)",
            "M ≤ M_1: x = h_0·(1 − √(1 − 2·M/(α_1·f_c·b·h_0²)))",
            "M > M_1: x = ξ_b·h_0, A'_s = (M − M_1)/(f_y·(h_0 − a'_s))",
            "A_M = α_1·f_c·b·x/f_y + A'_s",
            "A_min = ρ_min·b·h, A_s = max(A_M, A_min)",
            "ρ_min: 0.15 % on the ground, else 0.15 or 0.20 % and 45·f_t/f_y %",
        ),
        assumptions=(STRAIN_WORDS,),
        limitations=(
            SCOPE_CONCRETE,
            "One layer of steel on each side; no axial force and no flanges.",
            "Shear, crack width and anchorage need their own checks.",
            "Cantilever slabs count as a beam for the smallest reinforcement.",
        ),
        sources=(
            gb50010("6.2.1, 6.2.6, 6.2.7 and 6.2.10", "Bending of a rectangular section."),
            gb50010("Table 8.5.1 and 8.5.2", "Smallest reinforcement. GB 55008 now holds the rules of the table."),
        ),
        related=(
            "mechanical/C-1401",
            "mechanical/C-1406",
            "mechanical/C-4104",
            "mechanical/C-4103",
        ),
        formula=_formula,
    )
)
