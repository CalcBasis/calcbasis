"""mechanical/L-3002 — terrain category and roughness factor c_r(z), EN 1991-1-4 clause 4.3.2."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .l3005_en_peak_velocity_pressure import TERRAIN, Z0_II, Z_MAX

CALC_ID = "mechanical/L-3002"

EN_1991_1_4 = Source(
    title="EN 1991-1-4:2005, Eurocode 1: Actions on structures — Part 1-4: Wind actions",
    publisher="CEN",
    license_status="method_cited",
    section="4.3.2, expressions (4.4) and (4.5), Table 4.1",
    note="c_r(z) = k_r ln(z/z_0) for z_min ≤ z ≤ z_max, c_r(z) = c_r(z_min) below z_min, "
    "k_r = 0.19 (z_0/z_0,II)^0.07 with z_0,II = 0.05 m and z_max = 200 m; z_0 and z_min of the five "
    "terrain categories from Table 4.1. Read from a public copy of the 2005 edition with amendment "
    "A1:2010; the expressions are restated, not copied. The National Annex may give other values.",
)

CATEGORY = Param(
    "terrain_category",
    "Terrain category of Table 4.1: 0 sea and open coast, I lakes and flat country without obstacles, "
    "II low vegetation with isolated obstacles, III regular cover such as suburbs, villages and forest, "
    "IV at least 15 % covered by buildings over 15 m high.",
    kind="choice",
    choices=tuple(TERRAIN),
)


def _formula(v, ctx):
    category, height = v["terrain_category"], v["height"]
    z0, zmin = TERRAIN[category]
    z = max(height, zmin)
    if height < zmin:
        ctx.warn(
            "below_minimum_height",
            f"The height ({height:g} m) is below z_min = {zmin:g} m of terrain category {category}; "
            "c_r(z_min) was used, as the code asks.",
        )
    kr = 0.19 * (z0 / Z0_II) ** 0.07
    return {
        "roughness_factor": kr * math.log(z / z0),
        "terrain_factor": kr,
        "roughness_length": z0,
        "minimum_height": zmin,
        "height_used": z,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Roughness factor c_r(z) (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Roughness factor c_r(z) of Eurocode 1 for terrain category 0, I, II, III or IV at a height "
            "above ground, with the terrain factor k_r, the roughness length z_0 and the minimum height "
            "z_min of Table 4.1. Below z_min the factor keeps its value at z_min. It scales the basic wind "
            "velocity to the mean wind velocity v_m(z) = c_r c_o v_b of mechanical/L-3004."
        ),
        keywords=(
            "EN 1991-1-4",
            "Eurocode 1",
            "roughness factor",
            "cr(z)",
            "terrain factor",
            "kr",
            "roughness length",
            "z0",
            "terrain category",
            "欧标风荷载",
            "粗糙度系数",
            "地形类别",
            "地面粗糙度长度",
        ),
        inputs=(
            CATEGORY,
            Param("height", "Height above ground z.", unit="m", symbol="z", hard_min=0.0, hard_max=Z_MAX),
        ),
        outputs=(
            Output("roughness_factor", "Roughness factor at the height.", "1", "c_r"),
            Output("terrain_factor", "Terrain factor of the category.", "1", "k_r"),
            Output("roughness_length", "Roughness length of the category.", "m", "z_0"),
            Output("minimum_height", "Minimum height of the category.", "m", "z_min"),
            Output("height_used", "Height the factor was evaluated at.", "m", intermediate=True),
        ),
        formulas=(
            "k_r = 0.19·(z_0/0.05)^0.07",
            "c_r = k_r·ln(z/z_0), z not below z_min",
        ),
        assumptions=("One terrain category applies upwind of the site.",),
        limitations=(
            "Heights up to 200 m, the limit of the profile in the code.",
            "No transition between categories (Annex A.2) and no displacement height (Annex A.5).",
        ),
        sources=(EN_1991_1_4,),
        related=("mechanical/L-3004", "mechanical/L-3005"),
        formula=_formula,
    )
)
