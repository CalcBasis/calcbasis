"""mechanical/J-3203 — brick masonry with reinforced concrete or mortar faces under eccentric load (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    COMPOSITE_BARS,
    COMPOSITE_LIMITS,
    FACE,
    FACE_STRENGTH,
    LAYER_BARS,
    SCOPE,
    STRENGTH,
    composite_shape,
    eccentric_section,
    face_rules,
    gb50003,
    overloaded,
    scope_error,
)

CALC_ID = "mechanical/J-3203"


def _formula(v, ctx):
    width, depth, wide, face = composite_shape(CALC_ID, v)
    slender = 1000.0 * v["effective_height"] / depth
    if slender > 28.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, f"the ratio of {slender:.4g} is above 28.", "Use a deeper section.")
    mortar, bar, limit = v["face"].startswith("M"), LAYER_BARS[v["bar_grade"]], COMPOSITE_LIMITS[v["bar_grade"]]
    middle = v["strength"] * width
    line = middle + (FACE_STRENGTH[v["face"]] - v["strength"]) * wide
    near = (0.9 if mortar else 1.0) * bar * v["near_bars"]
    part = eccentric_section(
        CALC_ID,
        (depth, face, line, middle),
        (near, v["far_bars"], bar, limit, v["bar_distance"]),
        v["eccentricity"],
        slender,
    )
    capacity = part.pop("eccentric_resistance")
    face_rules(v, ctx)
    if part["compressed_depth"] < 2.0 * v["bar_distance"]:
        ctx.warn("shallow", "The compressed depth is below 2·a: the bars there may not reach their strength.")
    least = min(v["near_bars"] / (0.001 if mortar else 0.002), v["far_bars"] / 0.001)
    if least < width * depth * (1.0 - 1e-9):
        ctx.warn("few_bars", "Bars: at least 0.2 % on the compressed side (0.1 % with mortar) and 0.1 % on the other.")
    return part | {
        "capacity": capacity,
        "utilization": overloaded(v, ctx, capacity),
        "relative_depth": part["compressed_depth"] / (depth - v["bar_distance"]),
        "limit_depth": limit,
        "slenderness": slender,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Brick masonry with reinforced concrete or mortar faces under eccentric load (GB 50003)",
        version="1.0.0",
        summary="Eccentric load that brickwork carries together with two reinforced faces of concrete or mortar.",
        keywords=(
            "composite masonry",
            "concrete face",
            "mortar face",
            "reinforced brick column",
            "组合砖砌体",
            "组合砖柱",
            "钢筋混凝土面层",
            "钢筋砂浆面层",
            "eccentric load",
            "large eccentricity",
            "small eccentricity",
            "偏心受压",
            "大偏心受压",
            "小偏心受压",
            "附加偏心距",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param("force", "Design axial force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "eccentricity",
                "Eccentricity M/N from design values. Less than 0.05·h counts as 0.05·h.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
            ),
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
                "Effective height for bending in the direction of the eccentricity (mechanical/J-1403).",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "near_bars",
                "Area of the bars in the face near the force.",
                unit="mm**2",
                symbol="A_s'",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "far_bars",
                "Area of the bars in the other face.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            COMPOSITE_BARS,
            Param(
                "bar_distance",
                "Distance from the centre of the bars to the near edge of the section.",
                unit="mm",
                symbol="a",
                required=False,
                default=35.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("capacity", "Load that the section carries at this eccentricity.", "kN", "N_u"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("compressed_depth", "Depth of the compressed part.", "mm", "x"),
            Output("relative_depth", "The same over the useful depth.", "1", "ξ"),
            Output("limit_depth", "Limit between large and small eccentricity.", "1", "ξ_b"),
            Output("far_stress", "Stress of the far bars, tension positive.", "MPa", "σ_s"),
            Output("extra_eccentricity", "Additional eccentricity from the slenderness.", "mm", "e_a"),
            Output("slenderness", "Effective height over the depth.", "1", "β"),
        ),
        formulas=(
            "N ≤ N_u = f·A' + f_c·A_c' + η_s·f_y'·A_s' - σ_s·A_s",
            "x from f·S_N + f_c·S_cN + η_s·f_y'·A_s'·e_N' - σ_s·A_s·e_N = 0",
            "e_N = e + e_a + h/2 - a, e_N' = e + e_a - (h/2 - a)",
            "e_a = β²·h/2200·(1 - 0.022·β), β = H_0/h, e ≥ 0.05·h",
            "σ_s = f_y for ξ = x/h_0 ≤ ξ_b, else 650 - 800·ξ within ±f_y",
            "ξ_b = 0.47 for HPB300, 0.44 for HRB335, 0.36 for HRB400",
            "η_s = 1.0 for concrete faces, 0.9 for mortar faces",
        ),
        assumptions=(
            "The two faces are alike, and ties hold their bars.",
            "The faces are bonded to the brickwork, so that the section works as one.",
            "Where the stress of the far bars steps at the limit depth, the lower resistance is taken.",
        ),
        limitations=(
            SCOPE,
            "A pier of a wall may be checked as its rectangular part alone.",
            "Ties: 4 to 6 mm, at most 500 mm and 20 bar diameters apart.",
            "Check the other direction as a central load (mechanical/J-3202), and also for a very small eccentricity.",
        ),
        sources=(
            gb50003("8.2.4 to 8.2.6", "Equations 8.2.4-1 to 8.2.4-6 and 8.2.5-1 to 8.2.5-3, and the limit depths."),
        ),
        related=(
            "mechanical/J-1403",
            "mechanical/J-2001",
            "mechanical/J-3202",
            "mechanical/J-3205",
            "mechanical/J-4401",
        ),
        formula=_formula,
    )
)
