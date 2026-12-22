"""mechanical/L-2003 — wind exposure category, ASCE 7-02 6.5.6."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import FT, asce7_02, warn_edition

CALC_ID = "mechanical/L-2003"

ROUGHNESS = {"urban_suburban_wooded": "B", "open_country": "C", "water": "D", "flats_or_ice": "D"}
INDEX = {"B": 1.0, "C": 2.0, "D": 3.0}


def _formula(v, ctx):
    warn_edition(ctx)
    h, fetch = v["height"] / FT, v["fetch"] / FT
    rough = ROUGHNESS[v["upwind_surface"]]
    if v["upwind_surface"] == "water" and v["hurricane_prone"] == "yes":
        rough = "C"
        ctx.warn("hurricane_water", "Water in hurricane-prone regions counts as surface roughness C.")
    need_b = 1500.0 if h <= 30.0 * (1.0 + 1e-9) else max(2630.0, 10.0 * h)
    need_d, inland = max(5000.0, 10.0 * h), max(660.0, 10.0 * h)
    category = "C"
    if (rough == "B" and fetch >= need_b * (1.0 - 1e-9)) or (rough == "D" and fetch >= need_d * (1.0 - 1e-9)):
        category = rough
    if v["water_fetch"] is not None and v["hurricane_prone"] == "no" and rough != "D":
        if v["water_fetch"] / FT >= need_d * (1.0 - 1e-9) and fetch <= inland * (1.0 + 1e-9):
            category = "D"
            ctx.warn("shoreline", "The site is close to open water: exposure D extends inland.")
    ctx.warn("exposure_" + category.lower(), f"Exposure {category} for this wind direction.")
    return {
        "exposure_index": INDEX[category],
        "length_for_b": need_b * FT,
        "length_for_d": need_d * FT,
        "inland_distance": inland * FT,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind exposure category B, C or D (ASCE 7-02)",
        version="1.0.0",
        summary="Exposure category B, C or D of a site for one wind direction to ASCE 7-02, from the upwind surface, how far it extends, the building height and nearby open water.",
        keywords=(
            "ASCE 7-02",
            "exposure category",
            "surface roughness",
            "exposure B C D",
            "upwind fetch",
            "shoreline exposure D",
            "美标风荷载",
            "暴露类别",
            "地面粗糙度",
            "上风向长度",
        ),
        inputs=(
            Param(
                "upwind_surface",
                "Surface next to the site, upwind: urban_suburban_wooded, open_country, water, or flats_or_ice (mud flats, salt flats, unbroken ice).",
                kind="choice",
                choices=tuple(ROUGHNESS),
            ),
            Param("fetch", "Distance this surface extends upwind of the site.", unit="m", symbol="x_1", hard_min=0.0),
            Param(
                "height",
                "Height of the building or structure.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water_fetch",
                "Length of open water or flats beyond that surface, for sites near a shore.",
                unit="m",
                symbol="x_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "hurricane_prone",
                "Site in a hurricane-prone region; water there counts as roughness C.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="Outside hurricane-prone regions, on the safe side.",
            ),
        ),
        outputs=(
            Output("exposure_index", "Exposure: 1 = B, 2 = C, 3 = D.", "1", "exposure"),
            Output("length_for_b", "Upwind length needed for exposure B.", "m", "x_B"),
            Output("length_for_d", "Upwind length needed for exposure D.", "m", "x_D"),
            Output("inland_distance", "Distance that exposure D extends inland.", "m", "x_in"),
        ),
        formulas=(
            "exposure B: roughness B for x_1 ≥ max(2630 ft, 10 h); 1500 ft for h ≤ 30 ft",
            "exposure D: roughness D for x_1 ≥ max(5000 ft, 10 h), and inland up to max(660 ft, 10 h) from the shore",
            "exposure C: all other cases",
        ),
        assumptions=(
            "Each wind direction is checked with the two 45° sectors on both sides of it; use the one with the higher loads.",
        ),
        limitations=(
            "In a transition zone the exposure with the largest wind forces applies.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02("6.5.6.1 to 6.5.6.3", "Surface roughness and exposure categories with their upwind distances."),
        ),
        related=(
            "mechanical/L-2006",
            "mechanical/L-2008",
            "mechanical/L-4002",
        ),
        formula=_formula,
    )
)
