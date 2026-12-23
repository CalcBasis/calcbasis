"""mechanical/A-7005 — fatigue category of bolted aluminium joints (EN 1999-1-3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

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
    load,
    need,
    positive,
)

CALC_ID = "mechanical/A-7005"


def _formula(v, ctx):
    out = detail_result(v, ctx, 56, 4.0, "bolted")
    if v["force_range"] is not None:
        gross = need(v, "gross_area", "The stress range")
        area = gross
        if v["bolts"] == "not_preloaded":
            area = need(v, "net_area", "A joint without preload")
            if area > gross:
                raise bad("The net area is above the gross area.", "Take the holes off.")
        out["stress_range"] = v["force_range"] / area * 1.0e3
    if v["load_path"] == "single_lap":
        ctx.warn("eccentric", "Add the bending from the offset of the plates to the stress range.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue category of bolted aluminium joints (EN 1999-1-3)",
        version="1.0.0",
        summary=(
            "Fatigue strength of aluminium plates at steel bolts, with or without preload, by Eurocode 9 part 1-3, and "
            "the nominal stress range that goes with it."
        ),
        keywords=(
            "bolted aluminium joint fatigue category",
            "aluminum lap joint bolts fatigue strength",
            "fatigue preloaded bolts aluminium plate",
            "铝合金 螺栓接头 疲劳 细节类别",
            "EN 1999-1-3 螺栓连接 疲劳强度",
        ),
        inputs=(
            choice(
                "bolts",
                "preloaded for high-strength steel bolts that carry by friction, not_preloaded for bolts in bearing.",
                "preloaded",
                "not_preloaded",
            ),
            choice(
                "load_path",
                "double_cover for plates on both sides, single_lap for one plate on another.",
                "double_cover",
                "single_lap",
            ),
            load("force_range", "Range of the force in the plate, for the stress range.", "kN", "ΔN", required=False),
            positive("gross_area", "Gross area of the plate.", "mm**2", "A", required=False),
            positive("net_area", "Net area of the plate.", "mm**2", "A_net", required=False),
            *EXPOSURE,
        ),
        outputs=(
            *CATEGORY_OUT[:1],
            Output("stress_range", "Nominal stress range.", "MPa", "Δσ"),
            *CATEGORY_OUT[1:],
        ),
        formulas=(
            "Δσ_tab = 56, m_1 = m_2 = 4",
            "Δσ = ΔN/A with preloaded bolts, ΔN/A_net without preload",
            *CATEGORY_FORMULAS,
        ),
        assumptions=("N_D = 5 million cycles in mild surroundings. The curve has one slope.", WET),
        limitations=(
            EN_FATIGUE_NOTE,
            LOW_ALLOYS,
            "Lap joints with flat, parallel surfaces; holes drilled, or punched and then reamed above 6 mm.",
            "Preloaded bolts of class 8.8 or higher.",
            "The bolts themselves need a fatigue check to EN 1993-1-9.",
        ),
        sources=(en1999_fatigue("Annex J, tables J.15 and J.16; 6.4, table 6.2", "Bolted joints."),),
        related=("mechanical/A-7006", "mechanical/A-7007", "mechanical/A-6101"),
        formula=_formula,
    )
)
