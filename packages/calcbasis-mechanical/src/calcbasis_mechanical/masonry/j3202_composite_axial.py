"""mechanical/J-3202 — brick masonry with reinforced concrete or mortar faces under central load (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    COMPOSITE_BARS,
    FACE,
    FACE_STRENGTH,
    LAYER_BARS,
    SCOPE,
    STRENGTH,
    composite_factor,
    composite_shape,
    face_rules,
    gb50003,
    overloaded,
    scope_error,
)

CALC_ID = "mechanical/J-3202"


def _formula(v, ctx):
    width, depth, wide, face = composite_shape(CALC_ID, v)
    slender = 1000.0 * v["effective_height"] / min(width, depth)
    if slender > 28.0 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, f"the ratio of {slender:.4g} is above 28, where the table ends.", "Use a thicker section."
        )
    faces, mortar = 2.0 * wide * face, v["face"].startswith("M")
    brickwork, ratio = width * depth - faces, v["bar_area"] / (width * depth)
    bars, factor = 0.9 if mortar else 1.0, composite_factor(slender, 100.0 * ratio)
    masonry = v["strength"] * brickwork
    full = masonry + FACE_STRENGTH[v["face"]] * faces + bars * LAYER_BARS[v["bar_grade"]] * v["bar_area"]
    capacity = factor * full / 1000.0
    face_rules(v, ctx)
    if ratio > 0.01 * (1.0 + 1e-9):
        ctx.warn("many_bars", "The table for the stability factor ends at 1 % of bars; its value for 1 % is used.")
    if ratio < (0.002 if mortar else 0.004) * (1.0 - 1e-9):
        ctx.warn("few_bars", "Each side should have bars of at least 0.2 % of the section, 0.1 % with mortar faces.")
    return {
        "capacity": capacity,
        "utilization": overloaded(v, ctx, capacity),
        "stability_factor": factor,
        "slenderness": slender,
        "bar_ratio": ratio,
        "masonry_area": brickwork,
        "face_area": faces,
        "bar_factor": bars,
        "masonry_share": masonry / full,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Brick masonry with reinforced concrete or mortar faces under central load (GB 50003)",
        version="1.0.0",
        summary="Central load that brickwork carries together with two reinforced faces of concrete or mortar.",
        keywords=(
            "composite masonry",
            "concrete face",
            "mortar face",
            "reinforced brick column",
            "组合砖砌体",
            "组合砖柱",
            "钢筋混凝土面层",
            "钢筋砂浆面层",
            "central load",
            "axial compression",
            "轴心受压",
            "稳定系数",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param("force", "Design axial force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "width",
                "Side b of the section, square to the eccentricity.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Total depth h with both faces, in the direction of the eccentricity.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "face_thickness",
                "Thickness of one face.",
                unit="mm",
                symbol="t_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "face_width",
                "Width of a face when it lies in a recess of the brickwork. Omit it for faces over the full width.",
                unit="mm",
                symbol="b_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            STRENGTH,
            FACE,
            Param(
                "effective_height",
                "Effective height (mechanical/J-1403).",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_area",
                "Area of all vertical bars.",
                unit="mm**2",
                symbol="A_s'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            COMPOSITE_BARS,
        ),
        outputs=(
            Output("capacity", "Load that the section carries.", "kN", "N_u"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("stability_factor", "Stability factor, Table 8.2.3.", "1", "φ_com"),
            Output("slenderness", "Effective height over the smaller side.", "1", "β"),
            Output("bar_ratio", "Bars over the whole section.", "1", "ρ"),
            Output("masonry_area", "Area of the brickwork.", "mm**2", "A"),
            Output("face_area", "Area of both faces.", "mm**2", "A_c"),
            Output("bar_factor", "Factor for the strength of the bars.", "1", "η_s"),
            Output("masonry_share", "Part of the load that the brickwork carries.", "1", "r_m"),
        ),
        formulas=(
            "N ≤ N_u = φ_com·(f·A + f_c·A_c + η_s·f_y'·A_s')",
            "A_c = 2·b_c·t_c, A = b·h - A_c",
            "η_s = 1.0 for concrete faces, 0.9 for mortar faces",
            "φ_com from β = H_0/min(b, h) and ρ = A_s'/(b·h), Table 8.2.3",
        ),
        assumptions=(
            "The two faces are alike, and ties hold their bars.",
            "The faces are bonded to the brickwork, so that the section works as one.",
            "Below a height to thickness ratio of 8, where the table starts, the values for 8 are used.",
        ),
        limitations=(
            SCOPE,
            "A pier of a wall may be checked as its rectangular part alone.",
            "Ties: 4 to 6 mm, at most 500 mm and 20 bar diameters apart.",
            "The smaller side of the section sets the slenderness. For a strip of wall enter 1000 mm as the width.",
        ),
        sources=(
            gb50003(
                "8.2.2, 8.2.3, 8.2.6",
                "Equation 8.2.3, Table 8.2.3, the strength of mortar faces and the rules for the bars.",
            ),
        ),
        related=(
            "mechanical/J-1403",
            "mechanical/J-2001",
            "mechanical/J-3201",
            "mechanical/J-3203",
            "mechanical/J-3204",
            "mechanical/J-4401",
        ),
        formula=_formula,
    )
)
