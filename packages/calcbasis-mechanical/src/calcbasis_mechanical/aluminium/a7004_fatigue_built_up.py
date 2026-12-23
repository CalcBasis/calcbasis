"""mechanical/A-7004 — fatigue categories of built-up aluminium beams (EN 1999-1-3)."""

from __future__ import annotations

from calcbasis import Calculation, register

from ._en1999_fatigue import (
    CATEGORY_FORMULAS,
    CATEGORY_OUT,
    EN_FATIGUE_NOTE,
    EXPOSURE,
    LOW_ALLOYS,
    QUALITY,
    WET,
    choice,
    detail_result,
    en1999_fatigue,
)

CALC_ID = "mechanical/A-7004"
# Tables J.11 and J.13
DETAILS = {
    "11.1_flange_splice_both_sides_ground": (40, 3.4),
    "11.2_flange_splice_one_side_ground": (40, 3.4),
    "11.3_flange_splice_both_sides": (36, 3.4),
    "11.4_flange_splice_one_side": (32, 3.4),
    "13.1_transverse_attachment": (23, 3.4),
    "13.2_longitudinal_attachment": (18, 3.4),
    "13.3_tee_full_penetration": (32, 4.3),
    "13.4_tee_double_fillet_root": (25, 4.3),
    "13.5_cover_plate": (20, 4.3),
}


def _formula(v, ctx):
    if v["detail"].startswith("13.4"):
        ctx.warn("throat_stress", "Use the stress range in the weld throat, not that in the flange.")
    category, slope = DETAILS[v["detail"]]
    return detail_result(v, ctx, category, slope, "welded")


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue category of built-up aluminium beams (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Fatigue strength of the flanges of welded aluminium beams at splices, attachments, end plates and cover "
            "plates, by Eurocode 9 part 1-3."
        ),
        keywords=(
            "aluminium welded beam fatigue flange splice",
            "aluminum cover plate end fatigue category",
            "built-up aluminium girder fatigue attachment",
            "铝合金 组合梁 疲劳 细节类别",
            "EN 1999-1-3 盖板 翼缘 疲劳",
        ),
        inputs=(
            choice(
                "detail",
                "Detail of table J.11 or J.13. 11.1 to 11.4: butt weld across the flange, made from both sides or one "
                "side, ground flush or not. 13.1: plate across the flange, thinner than 20 mm. 13.2: plate along the "
                "flange, at least 100 mm long. 13.3, 13.4: beam end on a plate, full penetration or double fillet "
                "weld with a/t up to 0.6. 13.5: cover plate at least 100 mm long, welded all round.",
                *DETAILS,
            ),
            *EXPOSURE,
        ),
        outputs=CATEGORY_OUT,
        formulas=(
            "Δσ_tab = 40, 40, 36, 32 for details 11.1 to 11.4; m_1 = 3.4",
            "Δσ_tab = 23, 18 for details 13.1, 13.2; m_1 = 3.4",
            "Δσ_tab = 32, 25, 20 for details 13.3 to 13.5; m_1 = 4.3",
            *CATEGORY_FORMULAS,
        ),
        assumptions=(
            "N_D = 5 million cycles in mild surroundings, m_2 = m_1 + 2.",
            WET,
            "Detail 11.4 is taken as 32 from table J.11. The number table J.12 beside it lists a curve for 18 instead.",
        ),
        limitations=(
            EN_FATIGUE_NOTE,
            LOW_ALLOYS,
            QUALITY,
            "Flange splices: quality B inside, C for 11.4; weld them before the web is welded on. Attachments: C.",
            "Check the welds between web and flange as well (details 5.4 and 5.5 of A-7002).",
        ),
        sources=(en1999_fatigue("Annex J, tables J.11 to J.14; 6.2.1; 6.4, table 6.2", "Built-up beams."),),
        related=("mechanical/A-7002", "mechanical/A-7003", "mechanical/A-7007"),
        formula=_formula,
    )
)
