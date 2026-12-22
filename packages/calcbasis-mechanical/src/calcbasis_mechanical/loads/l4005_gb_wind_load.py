"""mechanical/L-4005 — characteristic wind load on the main structure, GB 50009-2012 clause 8.1.1."""

from __future__ import annotations

from dataclasses import replace

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .l4003_gb_height_factor import HEIGHT, TERRAIN, height_factor

CALC_ID = "mechanical/L-4005"

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.1.1, expression (8.1.1-1); 8.1.2; 8.4.1",
    note="w_k = β_z μ_s μ_z w_0 for the main load-bearing structure (8.1.1-1), the lower limit of "
    "0.3 kN/m² on the basic wind pressure (8.1.2) and the conditions under which along-wind vibration has "
    "to be considered (8.4.1: buildings over 30 m high with a height-to-width ratio above 1.5, and "
    "structures with a fundamental period above 0.25 s) were read from a public full-text copy of the "
    "2012 edition (yuanlin8.com building code library). GB 55001-2021 4.6.2 keeps the 0.30 kN/m² minimum.",
)


def _formula(v, ctx):
    mu_z, roughness, height = v["height_factor"], v["terrain_roughness"], v["height"]
    if mu_z is not None:
        if roughness is not None or height is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: give height_factor, or terrain_roughness with height, not both.",
                hint="terrain_roughness and height are turned into μ_z here.",
            )
    else:
        if roughness is None or height is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give height_factor, or both terrain_roughness and height to have it computed.",
                hint="μ_z comes from GB 50009 Table 8.2.1 (mechanical/L-4003).",
            )
        mu_z, _ = height_factor(roughness, height)
    w0, mu_s, beta = v["basic_wind_pressure"], v["shape_coefficient"], v["gust_response_factor"]
    if mu_s == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: shape_coefficient is zero, which gives no wind load.",
            hint="Use the shape coefficient of the surface: positive for pressure, negative for suction.",
        )
    if w0 < 0.3:
        ctx.warn(
            "basic_wind_pressure_below_minimum",
            f"The basic wind pressure ({w0:g} kPa) is below the 0.3 kN/m² that GB 50009 clause 8.1.2 sets as "
            "the least value for design. The value given was used.",
        )
    return {"wind_load": beta * mu_s * mu_z * w0, "height_factor": mu_z}


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on the main structure w_k (GB 50009)",
        version="1.0.0",
        summary=(
            "Characteristic wind load per unit area on the main load-bearing structure by GB 50009-2012 "
            "clause 8.1.1: w_k = β_z μ_s μ_z w_0, from the basic wind pressure, the shape coefficient of the "
            "surface, the height variation factor and the along-wind vibration factor. The height factor "
            "can be given or computed from the roughness category and height. A negative shape coefficient "
            "gives suction. Cladding uses a different expression with the gust factor β_gz."
        ),
        keywords=(
            "GB 50009",
            "wind load",
            "characteristic wind load",
            "basic wind pressure",
            "shape coefficient",
            "wind vibration factor",
            "Chinese wind load",
            "风荷载标准值",
            "基本风压",
            "体型系数",
            "风振系数",
            "风压高度变化系数",
            "主体结构风荷载",
            "国标风荷载",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure w_0 of the site (50-year return period unless the design asks otherwise).",
                unit="kPa",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=2.0,
                range_reason="tabulated basic wind pressures in China are about 0.2 to 1.9 kN/m²",
            ),
            Param(
                "shape_coefficient",
                "Shape coefficient μ_s of the surface or structure (GB 50009 Table 8.3.1): positive for "
                "pressure on the surface, negative for suction.",
                symbol="μ_s",
                hard_min=-5.0,
                hard_max=5.0,
            ),
            Param(
                "gust_response_factor",
                "Along-wind vibration factor β_z at the height.",
                symbol="β_z",
                default=1.0,
                default_reason="no along-wind dynamic amplification, for structures to which GB 50009 8.4.1 does "
                "not apply (not over 30 m high or not slender, fundamental period not over 0.25 s)",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "height_factor",
                "Height variation factor μ_z. Optional: left out, it is computed from terrain_roughness and height.",
                symbol="μ_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            replace(TERRAIN, required=False),
            replace(HEIGHT, required=False),
        ),
        outputs=(
            Output("wind_load", "Characteristic wind load per unit area, negative for suction.", "kPa", "w_k"),
            Output("height_factor", "Height variation factor used.", "1", "μ_z"),
        ),
        formulas=("w_k = β_z·μ_s·μ_z·w_0",),
        assumptions=("The load acts normal to the surface and is taken at the height the factors refer to.",),
        limitations=(
            "For the main structure only: cladding and its fixings use w_k = β_gz μ_s1 μ_z w_0 with the gust "
            "factor and local shape coefficients.",
            "β_z is an input; it is not derived from the dynamic properties of the structure here.",
            "Does not apply the requirements that GB 55001-2021 adds for the amplification of the wind load; "
            "check that code separately.",
            "No terrain correction of μ_z and no interference factor for groups of tall buildings.",
        ),
        sources=(GB_50009,),
        related=("mechanical/L-4003", "mechanical/L-1006", "mechanical/L-2007", "mechanical/L-3005"),
        formula=_formula,
    )
)
