"""mechanical/L-4002 — ground roughness category, GB 50009-2012 8.2.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_wind_sources import gb50009
from .l4003_gb_height_factor import ROUGHNESS

CALC_ID = "mechanical/L-4002"

LAND = ("sea_coast_lake_desert", "open_country", "city")
LETTERS = tuple(ROUGHNESS)


def _formula(v, ctx):
    rows = v["areas"]
    out = {}
    if v["surroundings"] == "city":
        if not rows:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a city site needs the areas and building heights.",
                hint="Give one row for each part of the 2 km upwind half circle; open ground has height 0.",
            )
        total = sum(r["area"] for r in rows)
        mean = sum(r["area"] * r["building_height"] for r in rows) / total
        out["mean_height"] = mean
        out["area_share"] = total / (math.pi * 2000.0**2 / 2.0)
        if out["area_share"] < 0.99 or out["area_share"] > 1.01:
            ctx.warn("area_differs", "The rows do not add up to the half circle of 2 km radius (6.283 km²).")
        letter = "D" if mean >= 18.0 else "C" if mean > 9.0 else "B"
    else:
        if rows:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: building heights are used for a city site only.",
                hint="Choose city, or leave the areas out.",
            )
        letter = "A" if v["surroundings"] == "sea_coast_lake_desert" else "B"
    _, exponent, cutoff, gradient = ROUGHNESS[letter]
    ctx.warn("category", f"Ground roughness category {letter}.")
    return {
        "category_index": float(LETTERS.index(letter) + 1),
        "profile_exponent": exponent / 2.0,
        "cutoff_height": cutoff,
        "gradient_height": gradient,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ground roughness category A to D (GB 50009 8.2.1)",
        version="1.0.0",
        summary="Ground roughness category for wind loads to GB 50009-2012: A for sea, coast, lake shore and desert, B for open country, and B, C or D in a city from the mean building height in the upwind half circle of 2 km radius.",
        keywords=(
            "GB 50009",
            "ground roughness category",
            "terrain roughness A B C D",
            "mean building height",
            "wind profile exponent",
            "地面粗糙度类别",
            "粗糙度 A B C D 类",
            "半圆影响范围",
            "平均高度",
            "国标风荷载",
        ),
        inputs=(
            Param(
                "surroundings",
                "sea_coast_lake_desert (sea, islands, coast, lake shore, desert), open_country (fields, villages, woods, hills, sparse towns), or city.",
                kind="choice",
                choices=LAND,
            ),
            Param(
                "areas",
                "City: parts of the upwind half circle of 2 km radius. Each building counts over its plan plus a strip as wide as its height; where strips overlap, use the higher one.",
                kind="table",
                required=False,
                fields=(
                    Param(
                        "area", "Area of this part.", unit="m^2", symbol="A_i", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "building_height",
                        "Building height of this part; 0 for open ground.",
                        unit="m",
                        symbol="h_i",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=100,
            ),
        ),
        outputs=(
            Output("category_index", "Category: 1, 2, 3, 4 for A, B, C, D.", "1", "category"),
            Output("mean_height", "Area-weighted mean building height.", "m", "h_m"),
            Output("area_share", "Sum of the areas over the area of the half circle.", "1", "ΣA_i/A_0"),
            Output("profile_exponent", "Exponent of the wind speed profile.", "1", "α"),
            Output("cutoff_height", "Height below which the pressure is constant.", "m", "z_b"),
            Output("gradient_height", "Gradient height.", "m", "H_G"),
        ),
        formulas=(
            "h_m = Σ h_i A_i/Σ A_i, A_0 = π (2000 m)²/2",
            "city: h_m ≥ 18 m: D; 9 m < h_m < 18 m: C; h_m ≤ 9 m: B",
            "sea, coast, lake shore, desert: A; open country: B",
        ),
        assumptions=("The half circle lies on the side of the strongest wind of the area, or of the prevailing wind.",),
        limitations=(
            "The mean-height rule is an approximation from the commentary, for use when no measured exponent exists.",
            "The overlap of the strips around buildings must be worked out before the areas are entered.",
        ),
        sources=(
            gb50009(
                "8.2.1 and its commentary",
                "Description of categories A to D; half circle of 2 km radius; limits 9 m and 18 m; exponents 0.12, 0.15, 0.22 and 0.30 with their cut-off and gradient heights.",
            ),
        ),
        related=(
            "mechanical/L-4003",
            "mechanical/L-4005",
        ),
        formula=_formula,
    )
)
