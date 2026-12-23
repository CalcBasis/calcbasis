"""mechanical/A-7001 — fatigue categories of plain aluminium members (EN 1999-1-3)."""

from __future__ import annotations

from calcbasis import Calculation, register

from ._en1999_fatigue import (
    CATEGORY_FORMULAS,
    CATEGORY_OUT,
    EN_FATIGUE_NOTE,
    EXPOSURE,
    LOW_ALLOYS,
    WET,
    bad,
    choice,
    detail_result,
    en1999_fatigue,
)

CALC_ID = "mechanical/A-7001"
# Table J.1: category for 7020 and for the other alloys
DETAILS = {"machined": (125, 90), "as_rolled_or_extruded": (80, 71), "hole_or_notch": (140, 100)}


def _formula(v, ctx):
    if v["alloy"] == "7020" and v["alloy_series"] != "7xxx" and v["environment"] != "mild":
        raise bad("Alloy 7020 belongs to the series 7xxx.", "Set alloy_series to 7xxx.")
    category = DETAILS[v["detail"]][0 if v["alloy"] == "7020" else 1]
    if v["detail"] == "hole_or_notch":
        ctx.warn("peak_stress", "Use the peak stress at the edge of the hole or notch, not the nominal stress.")
    return detail_result(v, ctx, category, 7.0, "plain")


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue category of plain aluminium members (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Fatigue strength of aluminium sheet, plate, extrusions, tubes and forgings without welds, and at holes and "
            "notches, by Eurocode 9 part 1-3."
        ),
        keywords=(
            "aluminium fatigue detail category plain member",
            "aluminum extrusion fatigue strength base metal",
            "fatigue category 71-7 hole aluminium",
            "铝合金 母材 疲劳 细节类别",
            "EN 1999-1-3 开孔 疲劳强度",
        ),
        inputs=(
            choice(
                "detail",
                "machined: sheet, plate, rod and bar with all surfaces machined, no re-entrant corners. "
                "as_rolled_or_extruded: sheet, plate, extrusions, tubes and forgings as delivered. hole_or_notch: "
                "drilled and reamed holes, and notches.",
                *DETAILS,
            ),
            choice("alloy", "Alloy 7020 has higher values.", "other", "7020"),
            *EXPOSURE,
        ),
        outputs=CATEGORY_OUT,
        formulas=(
            "Δσ_tab = 90 machined, 71 as rolled or extruded, 100 at holes and notches; m_1 = m_2 = 7",
            "Δσ_tab = 125, 80 and 140 for alloy 7020",
            *CATEGORY_FORMULAS,
        ),
        assumptions=(
            "N_D = 2 million cycles in mild surroundings. The curve has one slope.",
            "In severe marine air and sea water N_D = 10 million cycles is used here too, on the safe side.",
            WET,
        ),
        limitations=(
            EN_FATIGUE_NOTE,
            LOW_ALLOYS,
            "Surfaces without sharp corners, edges free of stress raisers, no score marks across the stress. Machined "
            "surfaces need a roughness R_z5 below 40 µm.",
            "Stress across the direction of extrusion: ask the maker about the seam welds of hollow sections.",
        ),
        sources=(en1999_fatigue("Annex J, tables J.1 and J.2; 6.2.1; 6.4, table 6.2", "Plain members."),),
        related=("mechanical/A-7006", "mechanical/A-7007", "mechanical/A-7009"),
        formula=_formula,
    )
)
