"""mechanical/L-4007 — wind load factors and their lower limits, GB 55001-2021 4.6."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_live_sources import gb55001

CALC_ID = "mechanical/L-4007"

TERRAIN_MINIMUM = {"flat": 1.0, "hill": 1.0, "basin_or_valley": 0.75, "mouth_of_valley": 1.2}


def _formula(v, ctx):
    mu_z = v["height_factor"]
    limit = 1.2 if v["member"] == "main_structure" else 1.0 + 0.7 / math.sqrt(mu_z)
    given = v["amplification"]
    factor = limit if given is None else max(limit, given)
    if given is None:
        ctx.warn("minimum_used", "No calculated factor was given: the result uses the lower limit, not a design value.")
    elif given < limit:
        ctx.warn("minimum_governs", "The calculated factor is below the lower limit of GB 55001 4.6.5.")
    terrain, least = v["terrain_factor"], TERRAIN_MINIMUM[v["terrain"]]
    if v["terrain"] == "flat":
        if terrain is not None and terrain != 1.0:
            raise CalcError(
                "conflicting_inputs", f"{CALC_ID}: on flat ground the terrain factor is 1.0.", hint="Leave it out."
            )
        terrain = 1.0
    elif terrain is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: terrain {v['terrain']} needs terrain_factor.",
            hint="For hills see mechanical/L-4004; the lower limits are 1.0, 0.75 and 1.2.",
        )
    elif terrain < least:
        terrain = least
        ctx.warn("terrain_minimum", "The terrain factor is raised to the lower limit of GB 55001 4.6.6.")
    out = {"amplification_factor": factor, "minimum_amplification": limit, "terrain_factor_used": terrain}
    if v["basic_pressure"] is not None:
        basic = v["basic_pressure"]
        if basic < 0.3:
            basic = 0.3
            ctx.warn("basic_pressure_minimum", "The basic wind pressure is raised to 0.30 kN/m² (GB 55001 4.6.2).")
        out["wind_load"] = factor * v["shape_factor"] * mu_z * terrain * v["direction_factor"] * basic
        out["basic_pressure_used"] = basic
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind load factor limits of the Chinese general code (GB 55001)",
        version="1.0.0",
        summary="Lower limits of the wind amplification factor, 1.2 for the main structure and 1 + 0.7/√μ_z for cladding, of the terrain factor and of the basic pressure, with the resulting wind load, by GB 55001-2021 4.6.",
        keywords=(
            "GB 55001",
            "wind load amplification factor",
            "gust factor",
            "cladding",
            "terrain factor",
            "wind direction factor",
            "风荷载放大系数",
            "围护结构风荷载",
            "风向影响系数",
            "地形修正系数",
            "通用规范风荷载",
        ),
        inputs=(
            Param("member", "main_structure or cladding.", kind="choice", choices=("main_structure", "cladding")),
            Param(
                "height_factor",
                "Height factor of the wind pressure (mechanical/L-4003).",
                symbol="μ_z",
                hard_max=5.0,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "amplification",
                "Calculated wind vibration factor β_z or gust factor β_gz.",
                symbol="β",
                required=False,
                hard_max=10.0,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "terrain",
                "flat; hill or slope; basin_or_valley: closed ground between mountains; mouth_of_valley in the direction of the wind.",
                kind="choice",
                choices=tuple(TERRAIN_MINIMUM),
                default="flat",
                default_reason="Factor 1.0.",
            ),
            Param(
                "terrain_factor",
                "Terrain factor, not for flat ground.",
                symbol="η",
                required=False,
                hard_max=5.0,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "direction_factor",
                "Wind direction factor. Other values than 1.0 need at least 15 years of reliable wind records.",
                symbol="λ_d",
                hard_min=0.8,
                hard_max=1.5,
                default=1.0,
                default_reason="GB 55001 4.6.7.",
            ),
            Param(
                "shape_factor",
                "Shape factor of the wind load.",
                symbol="μ_s",
                hard_min=-10.0,
                hard_max=10.0,
                default=1.0,
                default_reason="Gives the load for a shape factor of 1.",
            ),
            Param(
                "basic_pressure",
                "Basic wind pressure, 50 years.",
                unit="kN/m^2",
                symbol="w_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("amplification_factor", "Amplification factor to use.", "1", "β_used"),
            Output("minimum_amplification", "Lower limit of the amplification factor.", "1", "β_min"),
            Output("wind_load", "Characteristic wind load.", "kN/m^2", "w_k"),
            Output("terrain_factor_used", "Terrain factor used.", "1", "η_used"),
            Output("basic_pressure_used", "Basic wind pressure used.", "kN/m^2", "w_0,used"),
        ),
        formulas=(
            "β_min = 1.2 (main structure), 1 + 0.7/√μ_z (cladding)",
            "β_used = max(β, β_min)",
            "w_k = β_used μ_s μ_z η λ_d w_0, w_0 ≥ 0.30 kN/m²",
        ),
        assumptions=("The amplification factor multiplies the mean wind load.",),
        limitations=(
            "The limits do not replace the calculation of β_z or β_gz.",
            "At least one direction must have a direction factor of 1.0 or more.",
        ),
        sources=(
            gb55001(
                "4.6.1, 4.6.2, 4.6.5, 4.6.6 and 4.6.7",
                "Limits 1.2, 1 + 0.7/√μ_z, 0.30 kN/m²; terrain 1.0, 0.75 and 1.20; direction 0.8 to 1.0.",
            ),
        ),
        related=(
            "mechanical/L-4003",
            "mechanical/L-4005",
        ),
        formula=_formula,
    )
)
