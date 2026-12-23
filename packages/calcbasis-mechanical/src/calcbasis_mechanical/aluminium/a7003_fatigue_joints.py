"""mechanical/A-7003 — fatigue categories of aluminium butt and fillet welded joints (EN 1999-1-3)."""

from __future__ import annotations

from calcbasis import Calculation, register

from ._en1999_fatigue import (
    CATEGORY_FORMULAS,
    CATEGORY_OUT,
    EN_FATIGUE_NOTE,
    EPS,
    EXPOSURE,
    LOW_ALLOYS,
    QUALITY,
    WET,
    bad,
    choice,
    detail_result,
    en1999_fatigue,
    positive,
)

CALC_ID = "mechanical/A-7003"
# Tables J.7 and J.9
DETAILS = {
    "7.1.1_ground_both_sides_flat": (56, 7.0),
    "7.1.2_ground_both_sides_shape": (45, 7.0),
    "7.2.1_both_sides_flat": (50, 4.3),
    "7.2.2_both_sides_shape_level_b": (40, 3.4),
    "7.2.3_both_sides_shape_level_c": (36, 3.4),
    "7.3.1_backing_flat": (40, 4.3),
    "7.3.2_backing_shape": (32, 3.4),
    "7.4.1_one_side_flat_level_b": (45, 4.3),
    "7.4.2_one_side_flat_level_c": (40, 4.3),
    "7.4.3_one_side_shape": (32, 3.4),
    "7.5_partial_penetration": (18, 3.4),
    "7.6_cruciform_full_penetration": (36, 3.4),
    "9.1_cruciform_double_fillet_toe": (28, 3.4),
    "9.2_cruciform_double_fillet_root": (25, 3.4),
    "9.3_cruciform_single_fillet_root": (12, 3.4),
    "9.4_lap_plate_toe": (23, 3.4),
    "9.5_lap_other_plate_toe": (18, 3.4),
    "9.6_lap_weld_throat": (14, 3.4),
}
THROAT = ("7.5", "9.2", "9.3", "9.6")


def _formula(v, ctx):
    detail = v["detail"]
    a, t = v["throat"], v["thickness"]
    if a is not None and t is not None:
        share = a / t
        if detail.startswith("9.1") and share <= 0.6 * (1.0 + EPS):
            raise bad("With a/t up to 0.6 the root cracks first.", "Use detail 9.2 with the stress in the throat.")
        if detail.startswith(("9.2", "9.3")) and share > 0.6 * (1.0 + EPS):
            ctx.warn("toe_first", "With a/t above 0.6 the crack at the weld toe decides. Check detail 9.1 as well.")
    if detail.startswith(THROAT):
        ctx.warn("throat_stress", "Use the stress range in the weld throat, not that in the plate.")
    category, slope = DETAILS[detail]
    return detail_result(v, ctx, category, slope, "welded")


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue category of aluminium butt, cruciform and lap joints (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Fatigue strength of aluminium joints welded across the stress: butt joints, cruciform and tee joints and "
            "lap joints, by Eurocode 9 part 1-3."
        ),
        keywords=(
            "aluminium butt weld fatigue category",
            "aluminum fillet weld fatigue cruciform joint",
            "fatigue strength transverse weld aluminium",
            "铝合金 对接焊缝 疲劳 细节类别",
            "EN 1999-1-3 角焊缝 十字接头 疲劳",
        ),
        inputs=(
            choice(
                "detail",
                "Detail of table J.7 or J.9. flat: flats and solids; shape: open shapes, for 7.3.2 and 7.4.3 also "
                "hollow ones. 7.1: caps ground flush on both sides. 7.2: welded from both sides. 7.3: from one side "
                "on a permanent backing. 7.4: from one side without backing. 7.5: partial penetration. 7.6: tee or "
                "cruciform with full penetration. 9.1, 9.2: double fillet weld, crack at the toe for a/t above 0.6 "
                "or at the root. 9.3: fillet weld on one side. 9.4 to 9.6: lap joint, crack in the plate at either "
                "toe or through the weld.",
                *DETAILS,
            ),
            positive("throat", "Throat of the fillet weld, to check the ratio a/t.", "mm", "a", required=False),
            positive("thickness", "Thickness of the stressed plate.", "mm", "t", required=False),
            *EXPOSURE,
        ),
        outputs=CATEGORY_OUT,
        formulas=(
            "Δσ_tab-m_1 = 56-7, 45-7 (7.1.1, 7.1.2); 50-4.3, 40-3.4, 36-3.4 (7.2.1 to 7.2.3)",
            "Δσ_tab-m_1 = 40-4.3, 32-3.4 (7.3.1, 7.3.2); 45-4.3, 40-4.3, 32-3.4 (7.4.1 to 7.4.3)",
            "Δσ_tab-m_1 = 18-3.4 (7.5), 36-3.4 (7.6); 28, 25, 12, 23, 18, 14-3.4 (9.1 to 9.6)",
            *CATEGORY_FORMULAS,
        ),
        assumptions=("N_D = 5 million cycles in mild surroundings, m_2 = m_1 + 2.", WET),
        limitations=(
            EN_FATIGUE_NOTE,
            LOW_ALLOYS,
            QUALITY,
            "Butt joints: quality B inside for 7.1.1, 7.2.1, 7.2.2, 7.4.1 and 7.6, C for the others, D for 7.5. Fillet "
            "welds: C.",
            "Run-off plates at the ends of the welds, cut off and ground flush along the stress; a taper flatter than "
            "1 in 4 where the width or thickness changes.",
        ),
        sources=(en1999_fatigue("Annex J, tables J.7 to J.10; 6.2.1; 6.4, table 6.2", "Joints between members."),),
        related=("mechanical/A-7002", "mechanical/A-7004", "mechanical/A-7007", "mechanical/A-6405"),
        formula=_formula,
    )
)
