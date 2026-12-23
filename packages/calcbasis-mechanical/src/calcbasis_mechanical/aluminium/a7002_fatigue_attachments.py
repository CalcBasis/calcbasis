"""mechanical/A-7002 — fatigue categories of aluminium members with attachments and lengthwise welds (EN 1999-1-3)."""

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
    choice,
    detail_result,
    en1999_fatigue,
    need,
    outside,
    positive,
)

CALC_ID = "mechanical/A-7002"
# Table J.3 (slope 3.4) and J.5 (slope 4.3); three values: thickness up to 4, 10 and 15 mm
DETAILS = {
    "3.1_short_attachment": (32, 3.4),
    "3.2_long_attachment": ((25, 23, 20), 3.4),
    "3.3_short_attachment_at_corner": (28, 3.4),
    "3.4_long_attachment_at_corner": ((23, 20, 18), 3.4),
    "3.5_plate_on_edge": (18, 3.4),
    "3.6_plate_on_edge_ground_radius": (36, 3.4),
    "3.7_plate_on_surface_ground_radius": (36, 3.4),
    "3.8_plate_on_surface": (23, 3.4),
    "5.1_butt_weld_ground_level_b": (63, 4.3),
    "5.2_butt_weld_ground_level_c": (56, 4.3),
    "5.3_butt_weld_not_ground": (45, 4.3),
    "5.4_fillet_weld_level_b": (45, 4.3),
    "5.5_fillet_weld_level_c": (40, 4.3),
    "5.6_intermittent_fillet_weld": (36, 4.3),
    "5.7_cope_hole": (28, 4.3),
}


def _formula(v, ctx):
    detail = v["detail"]
    category, slope = DETAILS[detail]
    thick = v["thickness"]
    if isinstance(category, tuple):
        thick = need(v, "thickness", "A long attachment")
        if thick > 15.0 * (1.0 + EPS):
            raise outside(CALC_ID, "The table ends at a plate of 15 mm.", "Use test data for thicker plates.")
        category = category[0 if thick <= 4.0 * (1.0 + EPS) else 1 if thick <= 10.0 * (1.0 + EPS) else 2]
    up = 0
    if v["plate_bending"] == "yes":
        if not detail.startswith("3."):
            raise outside(
                CALC_ID, "The bonus for plates in bending is for attachments (3.1 to 3.8).", "Set plate_bending to no."
            )
        if need(v, "thickness", "The bonus for bending") > 15.0 * (1.0 + EPS):
            raise outside(CALC_ID, "The bonus for bending ends at a plate of 15 mm.", "Set plate_bending to no.")
        up = 2
    return detail_result(v, ctx, category, slope, "welded", up)


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue category of aluminium members with welded attachments (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Fatigue strength of aluminium members with plates welded on and with welds along the member, by Eurocode 9 "
            "part 1-3."
        ),
        keywords=(
            "aluminium fatigue welded attachment category",
            "aluminum longitudinal weld fatigue strength",
            "fatigue bracket welded on aluminium",
            "铝合金 焊接附件 疲劳 细节类别",
            "EN 1999-1-3 纵向焊缝 疲劳",
        ),
        inputs=(
            choice(
                "detail",
                "Detail of table J.3 or J.5. 3.1 to 3.4: plate or cleat across the stress, short up to 20 mm along the "
                "stress, away from the edge or at a corner. 3.5, 3.6: plate on the edge without radius, or with a "
                "ground radius of at least 50 mm. 3.7, 3.8: upright plate on the surface, with such a radius or "
                "without. 5.1 to 5.3: butt weld along the stress, ground flush with inner quality B or C, or not "
                "ground. 5.4, 5.5: fillet weld along the stress, inner quality B or C. 5.6: intermittent weld, gap up "
                "to 25 times its length. 5.7: cope hole up to 25 mm radius.",
                *DETAILS,
            ),
            positive("thickness", "Thickness of the stressed plate.", "mm", "t", required=False),
            choice(
                "plate_bending",
                "yes if the plate bends so that its two faces have stresses of opposite sign.",
                "no",
                "yes",
                default="no",
                default_reason="Stress of one sign through the plate, the safe choice.",
            ),
            *EXPOSURE,
        ),
        outputs=CATEGORY_OUT,
        formulas=(
            "Δσ_tab = 32, 28 (short), 18, 36, 36, 23 for details 3.1, 3.3, 3.5 to 3.8; m_1 = 3.4",
            "Δσ_tab = 25, 23, 20 (3.2) or 23, 20, 18 (3.4) for t up to 4, 10, 15 mm",
            "Δσ_tab = 63, 56, 45, 45, 40, 36, 28 for details 5.1 to 5.7; m_1 = 4.3",
            "n_s = 2 up for a plate in bending with t ≤ 15 mm, details 3.1 to 3.8",
            *CATEGORY_FORMULAS,
        ),
        assumptions=("N_D = 5 million cycles in mild surroundings, m_2 = m_1 + 2.", WET),
        limitations=(
            EN_FATIGUE_NOTE,
            LOW_ALLOYS,
            QUALITY,
            "Attachments need quality C and ground undercuts. Along lengthwise welds no discontinuity may be longer "
            "than a tenth of the plate thickness or steeper than 1 in 4.",
            "The bonus for plates in bending is the recommended one. The national annex may refuse it.",
        ),
        sources=(
            en1999_fatigue("Annex J, tables J.3 to J.6; 6.2.1(11); 6.4, table 6.2", "Attachments, lengthwise welds."),
        ),
        related=("mechanical/A-7003", "mechanical/A-7004", "mechanical/A-7007"),
        formula=_formula,
    )
)
