"""mechanical/R-2001 — Bending reinforcement of a T- or I-section (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._beam import (
    ALONG,
    BARS,
    BOTTOM_FLANGE,
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    bending_steel,
    flanges,
    gb50010,
    least_ratio,
    limit_depth,
    stress_block,
    weak_concrete,
)

CALC_ID = "mechanical/R-2001"


def _formula(v, ctx):
    h0 = v["height"] - v["tension_cover"]
    if h0 <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tension_cover must be below height.",
            hint="It is the distance from the edge to the centre of the bars.",
        )
    grade, steel, b = v["concrete"], v["steel"], v["width"]
    wide, thick, low_wide, low_thick = flanges(v, CALC_ID)
    if thick >= h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: flange_height must be below the effective depth.",
            hint="The tension bars must lie below the flange.",
        )
    fy = STEEL[steel][1]
    alpha, _ = stress_block(grade)
    limit = limit_depth(grade, steel)
    r = bending_steel(
        v["moment"] * 1e6, b, h0, wide, thick, alpha * CONCRETE[grade][0], fy, limit, v["compression_cover"], CALC_ID
    )
    share = least_ratio(grade, steel)
    least = share * (b * v["height"] + (low_wide - b) * low_thick)
    if r["compression"] > 0.0:
        ctx.warn(
            "compression_steel",
            "The concrete alone cannot carry the moment. A deeper beam is often cheaper than steel on both sides.",
        )
    if r["tension"] < least:
        ctx.warn(
            "minimum_steel_governs", f"The smallest reinforcement of {100.0 * share:.3g} % decides, not the moment."
        )
    weak_concrete(grade, steel, ctx)
    return {
        "tension_steel": max(r["tension"], least),
        "compression_steel": r["compression"],
        "steel_by_moment": r["tension"],
        "minimum_steel": least,
        "minimum_ratio": 100.0 * share,
        "block_depth": r["depth"],
        "relative_depth": r["depth"] / h0,
        "limit_depth": limit,
        "flange_moment": r["flange"] / 1e6,
        "singly_moment": r["largest"] / 1e6,
        "in_web": 1.0 if r["depth"] > thick * (1.0 + 1e-9) else 0.0,
        "effective_depth": h0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bending reinforcement of a T- or I-section (GB/T 50010)",
        version="1.0.0",
        summary="Tension steel of a concrete T- or I-section with the flange on the compressed side, compression steel if the concrete alone is not enough, and the smallest steel area, to GB/T 50010, 6.2.11.",
        keywords=(
            "T-beam",
            "I-section",
            "bending reinforcement",
            "flanged beam",
            "rebar area",
            "doubly reinforced",
            "T形截面",
            "I形截面",
            "工字形截面",
            "受弯配筋",
            "翼缘",
            "第一类T形截面",
            "正截面受弯",
            "GB 50010",
        ),
        inputs=(
            positive("moment", "Design moment, with the load factors. It presses the flange.", "kN*m", "M"),
            positive("width", "Width of the beam, or of its web.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("flange_width", "Width of the compressed flange that counts (R-1409).", "mm", "b'_f"),
            positive("flange_height", "Thickness of the compressed flange.", "mm", "h'_f"),
            positive("tension_cover", "Distance from the tension edge to the centre of the tension bars.", "mm", "a_s"),
            CONCRETE_GRADE,
            BARS,
            positive(
                "compression_cover",
                "Distance from the compressed edge to the centre of the compression bars.",
                "mm",
                "a'_s",
                False,
            ),
            *BOTTOM_FLANGE,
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
            Output("minimum_ratio", "Smallest ratio of the tension steel.", "percent", "ρ_min"),
            Output("block_depth", "Depth of the stress block.", "mm", "x"),
            Output("relative_depth", "Depth of the stress block over the effective depth.", "1", "ξ"),
            Output("limit_depth", "Largest relative depth for which the tension steel yields.", "1", "ξ_b"),
            Output("flange_moment", "Moment that the flange carries alone.", "kN*m", "M_f"),
            Output("singly_moment", "Largest moment without compression steel.", "kN*m", "M_1"),
            Output("in_web", "0: the stress block stays in the flange, 1: it reaches into the web.", "1", "k_w"),
            Output("effective_depth", "Effective depth.", "mm", "h_0"),
        ),
        formulas=(
            "h_0 = h − a_s, M_f = α_1·f_c·b'_f·h'_f·(h_0 − h'_f/2)",
            "M ≤ M_f: x = h_0·(1 − √(1 − 2·M/(α_1·f_c·b'_f·h_0²))), A_M = α_1·f_c·b'_f·x/f_y",
            "M > M_f: M_w = M − α_1·f_c·(b'_f − b)·h'_f·(h_0 − h'_f/2)",
            "x = h_0·(1 − √(1 − 2·M_w/(α_1·f_c·b·h_0²))), A_M = α_1·f_c·(b·x + (b'_f − b)·h'_f)/f_y",
            "x > ξ_b·h_0: x = ξ_b·h_0, A'_s = (M − M_1)/(f_y·(h_0 − a'_s)), added to A_M",
            "A_min = ρ_min·(b·h + (b_f − b)·h_f), ρ_min = max(0.20 %, 45·f_t/f_y %)",
            "A_s = max(A_M, A_min)",
        ),
        assumptions=(ALONG,),
        limitations=(
            SCOPE,
            "One layer of steel on each side; no axial force.",
            "With the flange on the tension side, as over a support, use C-1403 with the width of the web.",
            "Shear, torsion, crack width and deflection need their own checks.",
        ),
        sources=(
            gb50010("6.2.6, 6.2.7, 6.2.10 and 6.2.11", "Bending of T- and I-sections."),
            gb50010("Table 8.5.1", "Smallest reinforcement, with the area of note 5."),
        ),
        related=(
            "mechanical/R-1409",
            "mechanical/R-2002",
            "mechanical/R-2004",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)
