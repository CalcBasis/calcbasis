"""mechanical/L-3006 — transition between terrain categories, EN 1991-1-4 Annex A.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_wind import en1991_1_4
from .l3005_en_peak_velocity_pressure import TERRAIN

CALC_ID = "mechanical/L-3006"

ORDER = tuple(TERRAIN)


def _formula(v, ctx):
    site, upwind = ORDER.index(v["site_category"]), ORDER.index(v["upwind_category"])
    limit = v["transition_distance"]
    if limit is None:
        limit = 2.0 if upwind == 0 else 1.0
    small = v["deviating_area_share"] is not None and v["deviating_area_share"] < 0.1
    if upwind >= site:
        ctx.warn("not_smoother", "The upwind terrain is not smoother than the site; the site category stays.")
        used = site
    elif small:
        ctx.warn("small_area", "The smoother area is less than 10 % of the area considered and was ignored.")
        used = site
    else:
        used = upwind if v["distance"] < limit else site
        if v["transition_distance"] is not None and v["height"] is not None and v["height"] > 50.0:
            ctx.warn("above_50_m", "Above 50 m Table A.1 gives no distance; the smoother category was used.")
            used = upwind
    z0, zmin = TERRAIN[ORDER[used]]
    return {
        "category_index": float(used),
        "roughness_length": z0,
        "minimum_height": zmin,
        "limit_distance": limit,
        "smoother_governs": 1.0 if used != site else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Terrain category near a change of roughness (EN 1991-1-4 A.2)",
        version="1.0.0",
        summary="Terrain category to use for a building near smoother terrain upwind: the smoother one within 2 km of category 0 or 1 km of categories I to III (procedure 1), or within your own distance from Table A.1 (procedure 2).",
        keywords=(
            "EN 1991-1-4",
            "terrain transition",
            "roughness change",
            "upstream distance",
            "Annex A.2",
            "terrain category near coast",
            "地面粗糙度变化",
            "上风向距离",
            "粗糙度过渡",
            "欧标风荷载",
        ),
        inputs=(
            Param("site_category", "Terrain category around the building (Table 4.1).", kind="choice", choices=ORDER),
            Param(
                "upwind_category", "Terrain category farther upwind in the 30° sector.", kind="choice", choices=ORDER
            ),
            Param(
                "distance",
                "Distance from the building to the change of terrain, upwind.",
                unit="km",
                symbol="x",
                hard_min=0.0,
            ),
            Param(
                "deviating_area_share",
                "Share of the area considered that has the smoother terrain; below 0.1 it is ignored.",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "transition_distance",
                "Procedure 2: distance x of Table A.1 for this height and change of category. Leave out for procedure 1.",
                unit="km",
                symbol="x_A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Procedure 2: height above ground, to check the 50 m limit.",
                unit="m",
                symbol="z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("category_index", "Category to use: 0, 1, 2, 3, 4 for terrain 0, I, II, III, IV.", "1", "category"),
            Output("roughness_length", "Roughness length of that category.", "m", "z_0"),
            Output("minimum_height", "Least height of that category.", "m", "z_min"),
            Output("limit_distance", "Distance within which the smoother category governs.", "km", "x_lim"),
            Output(
                "smoother_governs",
                "1 when the smoother upwind category is used, 0 when the site category stays.",
                "1",
                "i_s",
            ),
        ),
        formulas=(
            "procedure 1: x_lim = 2 km (upwind category 0), 1 km (upwind categories I to III)",
            "procedure 2: x_lim = x_A of Table A.1",
            "x < x_lim: smoother upwind category; x ≥ x_lim: category of the site",
        ),
        assumptions=("The wind sector is 30° wide, ±15° about the wind direction (4.3.2(2)).",),
        limitations=(
            "Table A.1 is not included: read the distance from the standard and enter it for procedure 2.",
            "Repeat the check for every wind sector; the National Annex may give another procedure.",
        ),
        sources=(
            en1991_1_4(
                "A.2(1), Procedures 1 and 2; 4.3.2(2) to (4)",
                "Distances of 2 km and 1 km of procedure 1; areas below 10 % may be ignored; above 50 m the smaller roughness length is used in procedure 2.",
            ),
        ),
        related=(
            "mechanical/L-3002",
            "mechanical/L-3005",
        ),
        formula=_formula,
    )
)
