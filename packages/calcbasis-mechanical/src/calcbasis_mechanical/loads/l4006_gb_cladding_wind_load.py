"""mechanical/L-4006 — characteristic wind load on cladding, GB 50009-2012 clause 8.1.1."""

from __future__ import annotations

from dataclasses import replace

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .l4003_gb_height_factor import HEIGHT, TERRAIN, height_factor
from .l4203_gb_gust_factor import gust_factor, minimum_factor

CALC_ID = "mechanical/L-4006"

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.1.1, expression (8.1.1-2); 8.1.2; 8.6.1",
    note="w_k = β_gz μ_s1 μ_z w_0 for cladding, with the gust factor of 8.6.1 and the local shape coefficient "
    "of 8.3.3 to 8.3.5; least basic wind pressure 0.3 kN/m². Read from a public full-text copy of the 2012 "
    "edition (yuanlin8.com building code library).",
)
GB_55001 = Source(
    title="GB 55001-2021, General code for engineering structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.6.5, item 2",
    note="Amplification factor for cladding not less than 1 + 0.7/√μ_z; read from a public full-text copy "
    "(yuanlin8.com building code library).",
)


def _formula(v, ctx):
    mu_z, beta, roughness, height = v["height_factor"], v["gust_factor"], v["terrain_roughness"], v["height"]
    have_site = roughness is not None and height is not None
    if (roughness is None) != (height is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: terrain_roughness and height go together.",
            hint="Give both to have μ_z and β_gz computed, or give height_factor and gust_factor directly.",
        )
    if mu_z is None or beta is None:
        if not have_site:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give height_factor and gust_factor, or terrain_roughness and height to compute "
                "whichever is left out.",
                hint="μ_z from mechanical/L-4003, β_gz from mechanical/L-4203.",
            )
        if mu_z is None:
            mu_z, _ = height_factor(roughness, height)
        if beta is None:
            beta = max(gust_factor(roughness, height)[0], minimum_factor(mu_z))
    w0, mu_s1 = v["basic_wind_pressure"], v["local_shape_coefficient"]
    if mu_s1 == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: local_shape_coefficient is zero, which gives no wind load.",
            hint="Use the local coefficient of the zone, combined with the internal pressure coefficient.",
        )
    least = minimum_factor(mu_z)
    if beta < least * (1.0 - 1e-9):
        ctx.warn(
            "gust_factor_below_gb55001_minimum",
            f"β_gz = {beta:.3f} is below 1 + 0.7/√μ_z = {least:.3f}, the least value for cladding in GB 55001-2021 "
            "4.6.5. The value given was used.",
        )
    if w0 < 0.3:
        ctx.warn(
            "basic_wind_pressure_below_minimum",
            f"The basic wind pressure ({w0:g} kPa) is below the 0.3 kN/m² least value of GB 50009 8.1.2 and "
            "GB 55001 4.6.2. The value given was used.",
        )
    return {"wind_load": beta * mu_s1 * mu_z * w0, "gust_factor": beta, "height_factor": mu_z}


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on cladding w_k (GB 50009)",
        version="1.0.0",
        summary=(
            "Characteristic wind load per unit area on cladding, curtain walls, windows and their fixings by "
            "GB 50009-2012 clause 8.1.1: w_k = β_gz μ_s1 μ_z w_0, from the basic wind pressure, the local "
            "shape coefficient (net of internal pressure), the height factor and the gust factor. μ_z and "
            "β_gz can be given or computed from the roughness category and height; a computed β_gz is not "
            "less than the GB 55001 minimum 1 + 0.7/√μ_z. A negative coefficient gives suction."
        ),
        keywords=(
            "GB 50009",
            "GB 55001",
            "cladding wind load",
            "curtain wall wind load",
            "local shape coefficient",
            "gust factor",
            "component and cladding",
            "Chinese wind load",
            "围护结构风荷载",
            "幕墙风荷载",
            "局部体型系数",
            "阵风系数",
            "国标风荷载",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure w_0 of the site.",
                unit="kPa",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=2.0,
                range_reason="tabulated basic wind pressures in China are about 0.2 to 1.9 kN/m²",
            ),
            Param(
                "local_shape_coefficient",
                "Local shape coefficient μ_s1 of the zone (8.3.3, 8.3.4), combined with the internal pressure "
                "coefficient (8.3.5): positive for pressure, negative for suction.",
                symbol="μ_s1",
                hard_min=-5.0,
                hard_max=5.0,
            ),
            Param(
                "gust_factor",
                "Gust factor β_gz. Optional: left out, it is computed from terrain_roughness and height.",
                symbol="β_gz",
                required=False,
                hard_min=1.0,
                hard_max=3.0,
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
            Output(
                "wind_load",
                "Characteristic wind load on the cladding per unit area, negative for suction.",
                "kPa",
                "w_k",
            ),
            Output("gust_factor", "Gust factor used.", "1", "β_gz"),
            Output("height_factor", "Height variation factor used.", "1", "μ_z"),
        ),
        formulas=("w_k = β_gz·μ_s1·μ_z·w_0", "β_gz not less than 1 + 0.7/√μ_z when computed"),
        assumptions=("The load acts normal to the surface and is taken at the height of the element.",),
        limitations=(
            "μ_s1 is an input; the zone coefficients and the area reduction of 8.3.3 and 8.3.4 are separate "
            "calculations.",
            "No terrain correction of μ_z.",
        ),
        sources=(GB_50009, GB_55001),
        related=("mechanical/L-4003", "mechanical/L-4203", "mechanical/L-4005", "mechanical/L-4001"),
        formula=_formula,
    )
)
