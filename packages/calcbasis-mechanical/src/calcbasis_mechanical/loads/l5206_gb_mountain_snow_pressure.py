"""mechanical/L-5206 — snow pressure at mountain sites and from snow depth, GB 50009-2012 7.1.4 and E.1.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_wind_sources import gb50009

CALC_ID = "mechanical/L-5206"


def _formula(v, ctx):
    if v["basis"] == "nearby_station":
        if v["nearby_pressure"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: nearby_station needs nearby_pressure.",
                hint="Give the 50-year snow pressure of open flat ground nearby.",
            )
        flat = v["nearby_pressure"]
        factor = 1.2 if v["mountain_site"] == "yes" else 1.0
        if factor > 1.0:
            ctx.warn(
                "survey_first", "The factor 1.2 is only for sites without measurements; a site survey comes first."
            )
    else:
        if v["snow_depth"] is None or v["snow_density"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: snow_depth needs the depth and the density.",
                hint="Give snow_depth and snow_density (the regional mean density).",
            )
        flat, factor = v["snow_depth"] * v["snow_density"] * 9.8 / 1000.0, 1.0
        if v["mountain_site"] == "yes":
            ctx.warn("measured_on_site", "The factor 1.2 is not applied to a depth measured at the site.")
    pressure = factor * flat
    out = {"site_snow_pressure": pressure, "flat_ground_pressure": flat, "mountain_factor": factor}
    if v["roof_coefficient"] is not None:
        out["roof_snow_load"] = v["roof_coefficient"] * pressure
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Snow pressure at a mountain site or from snow depth (GB 50009)",
        version="1.0.0",
        summary="Snow pressure at a mountain site without measurements, 1.2 times that of open flat ground nearby (GB 50009-2012 7.1.4), or snow pressure from measured snow depth and density (E.1.2).",
        keywords=(
            "GB 50009",
            "mountain snow",
            "snow pressure from depth",
            "snow density",
            "altitude",
            "山区雪压",
            "雪压 1.2",
            "积雪深度",
            "积雪密度",
            "由雪深求雪压",
        ),
        inputs=(
            Param(
                "basis",
                "nearby_station: from the pressure of open flat ground nearby; snow_depth: from depth and density.",
                kind="choice",
                choices=("nearby_station", "snow_depth"),
            ),
            Param(
                "mountain_site",
                "Is the site in the mountains, without snow measurements of its own?",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="The case of clause 7.1.4.",
            ),
            Param(
                "nearby_pressure",
                "Snow pressure of open flat ground nearby.",
                unit="kN/m^2",
                symbol="s_0",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "snow_depth",
                "Snow depth from the snow surface to the ground.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "snow_density",
                "Snow density; the regional mean where it is not measured.",
                unit="kg/m^3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roof_coefficient",
                "Roof snow coefficient, to get the roof load as well.",
                symbol="μ_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("site_snow_pressure", "Snow pressure at the site.", "kN/m^2", "s"),
            Output("flat_ground_pressure", "Snow pressure before the mountain factor.", "kN/m^2", "s_f"),
            Output("mountain_factor", "Factor for the mountain site.", "1", "k_m"),
            Output("roof_snow_load", "Characteristic roof snow load.", "kN/m^2", "s_k"),
        ),
        formulas=(
            "mountain site without data: s = 1.2 s_0",
            "from snow depth: s = h ρ g, g = 9.8 m/s²",
            "s_k = μ_r s",
        ),
        assumptions=("The nearby pressure and the depth are 50-year values.",),
        limitations=(
            "GB 50009 asks for a survey at mountain sites; the factor 1.2 is the fallback.",
            "Structures that are sensitive to snow use the 100-year pressure (GB 55001-2021 4.5.2).",
            "No altitude formula is given in the code.",
        ),
        sources=(
            gb50009(
                "7.1.4 and its commentary; E.1.2 formula (E.1.2)",
                "Factor 1.2 on the snow load of open flat ground nearby; s = hρg with g = 9.8 m/s².",
            ),
        ),
        related=(
            "mechanical/L-5202",
            "mechanical/L-5204",
        ),
        formula=_formula,
    )
)
