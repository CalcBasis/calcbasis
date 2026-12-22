"""mechanical/L-4001 — basic wind pressure w_0 from the basic wind speed, GB 50009-2012 appendix E.2.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-4001"

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Appendix E.2.4, expressions (E.2.4-1) to (E.2.4-3); 8.1.2",
    note="w_0 = ½ρ v_0² with ρ in t/m³; ρ = 0.001276/(1 + 0.00366 t)·(p − 0.378 p_vap)/100000 from air "
    "temperature (°C), pressure and vapour pressure (Pa), or ρ = 0.00125 e^(−0.0001 z) from the altitude z "
    "(m); least basic wind pressure 0.3 kN/m² (8.1.2). Read from the formula images of a public full-text "
    "copy of the 2012 edition (yuanlin8.com building code library). GB 55001-2021 4.6.2 keeps "
    "w_0 = ½ρ v_0² and the 0.30 kN/m² minimum. The city table E.5 is not reproduced.",
)


def _formula(v, ctx):
    rho, t, p, pv = v["air_density"], v["air_temperature"], v["air_pressure"], v["vapour_pressure"]
    if rho is not None and (t is not None or p is not None):
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: give air_density, or air_temperature with air_pressure, not both.",
            hint="Leave both out to estimate the density from the site altitude.",
        )
    if (t is None) != (p is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: air_temperature and air_pressure go together in expression (E.2.4-2).",
            hint="Give both, or neither to use the site altitude.",
        )
    if rho is not None:
        method = 0.0
    elif t is not None:
        if pv is None:
            pv = 0.0
            ctx.default_used("vapour_pressure", 0.0, "Pa", "dry air: no vapour pressure given")
        if 0.378 * pv >= p:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the vapour pressure is too high for the air pressure given.",
                hint="Vapour pressure is a few kPa at most; air pressure is about 100 kPa at sea level.",
            )
        rho = 1000.0 * 0.001276 / (1.0 + 0.00366 * t) * (p - 0.378 * pv) / 100000.0
        method = 1.0
    else:
        rho = 1000.0 * 0.00125 * math.exp(-0.0001 * v["site_altitude"])
        method = 2.0
    w0 = 0.5 * rho * v["basic_wind_speed"] ** 2 / 1000.0
    if w0 < 0.3:
        ctx.warn(
            "below_minimum_basic_wind_pressure",
            f"w_0 = {w0:.3f} kN/m² is below the 0.3 kN/m² that GB 50009 8.1.2 and GB 55001 4.6.2 set as the "
            "least value; use 0.3 kN/m² in design.",
        )
    return {
        "basic_wind_pressure": w0,
        "design_basic_wind_pressure": max(w0, 0.3),
        "air_density": rho,
        "density_route": method,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Basic wind pressure w_0 from wind speed (GB 50009)",
        version="1.0.0",
        summary=(
            "Basic wind pressure w_0 = ½ρ v_0² of GB 50009-2012 appendix E.2.4 from the basic wind speed "
            "(10-minute mean at 10 m over open flat ground, 50-year return period). The air density can be "
            "given, computed from air temperature, pressure and vapour pressure, or estimated from the site "
            "altitude; at sea level the estimate is 1.25 kg/m³. The design value is not less than "
            "0.3 kN/m². The city table of basic wind pressures is not included."
        ),
        keywords=(
            "GB 50009",
            "GB 55001",
            "basic wind pressure",
            "basic wind speed",
            "air density",
            "Bernoulli",
            "w0",
            "Chinese wind load",
            "基本风压",
            "基本风速",
            "空气密度",
            "风速换算风压",
            "国标风荷载",
        ),
        inputs=(
            Param(
                "basic_wind_speed",
                "Basic wind speed v_0: 10-minute mean at 10 m over open flat ground, 50-year return period.",
                unit="m/s",
                symbol="v_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=15.0,
                soft_max=60.0,
                range_reason="basic wind speeds in China are about 20 to 55 m/s",
            ),
            Param(
                "site_altitude",
                "Altitude of the site above sea level, for the density estimate (E.2.4-3).",
                unit="m",
                symbol="z",
                default=0.0,
                default_reason="sea level, ρ = 1.25 kg/m³; give the altitude for sites on high ground",
                hard_min=-500.0,
                hard_max=6000.0,
            ),
            Param(
                "air_density",
                "Air density ρ, when known. Optional.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.4,
                hard_max=1.6,
            ),
            Param(
                "air_temperature",
                "Air temperature t for expression (E.2.4-2). Optional, with air_pressure.",
                unit="degC",
                symbol="t",
                required=False,
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param(
                "air_pressure",
                "Air pressure p for expression (E.2.4-2). Optional, with air_temperature.",
                unit="Pa",
                symbol="p",
                required=False,
                hard_min=30000.0,
                hard_max=110000.0,
            ),
            Param(
                "vapour_pressure",
                "Water vapour pressure p_vap for expression (E.2.4-2). Optional; 0 (dry air) if left out.",
                unit="Pa",
                symbol="p_vap",
                required=False,
                hard_min=0.0,
                hard_max=10000.0,
            ),
        ),
        outputs=(
            Output("basic_wind_pressure", "Basic wind pressure from the wind speed.", "kPa", "w_0"),
            Output(
                "design_basic_wind_pressure", "Basic wind pressure for design, not less than 0.3 kN/m².", "kPa", "w_0,d"
            ),
            Output("air_density", "Air density used.", "kg/m**3", "ρ"),
            Output(
                "density_route",
                "How the density was found: 0 given, 1 from temperature and pressure, 2 from altitude.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "w_0 = ρ·v_0²/2",
            "ρ = 0.001276/(1 + 0.00366·t)·(p − 0.378·p_vap)/100000 (t/m³)",
            "ρ = 0.00125·e^(−0.0001·z) (t/m³)",
            "w_0,d = max(w_0, 0.3 kN/m²)",
        ),
        assumptions=("The wind speed is already the 50-year, 10-minute, 10 m value over open flat ground.",),
        limitations=(
            "The statistics that give the basic wind speed from annual maxima are in appendix E.3 "
            "(mechanical/L-1006 converts between return periods).",
            "The city table E.5 of basic wind pressures is not included.",
        ),
        sources=(GB_50009,),
        related=("mechanical/L-1006", "mechanical/L-4005", "mechanical/L-4006"),
        formula=_formula,
    )
)
