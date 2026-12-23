"""mechanical/C-1008 — Frost depth of a site and depth of the base (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, not_negative, positive

CALC_ID = "mechanical/C-1008"
SOILS = {"clay": 1.00, "silt_or_fine_sand": 1.20, "medium_to_gravelly_sand": 1.30, "coarse_stones": 1.40}
HEAVE = {"none": 1.00, "weak": 0.95, "medium": 0.90, "strong": 0.85, "very_strong": 0.80}
PLACES = {"open_country": 1.00, "city_edge": 0.95, "city": 0.90}


def _formula(v, ctx):
    soil, heave, place = SOILS[v["soil"]], HEAVE[v["frost_heave"]], PLACES[v["surroundings"]]
    frozen = v["standard_frost_depth"] * soil * heave * place
    layer = v["frozen_layer"]
    if layer > 0.0 and v["frost_heave"] in ("strong", "very_strong"):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no frozen soil may stay below the base when the frost heave is {v['frost_heave'].replace('_', ' ')}.",
            hint="Leave frozen_layer out. 5.1.8 allows it only for no, weak and medium heave.",
        )
    if layer > frozen:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: frozen_layer is above the frost depth of {frozen:.4g} m.",
            hint="Check frozen_layer.",
        )
    if layer > 0.0:
        ctx.warn(
            "frozen_soil_below",
            "This leaves frozen soil below the base. 5.1.8 means it for areas with deep seasonal frost and wants local experience.",
        )
    return {
        "site_frost_depth": frozen,
        "least_depth": frozen - layer,
        "soil_factor": soil,
        "heave_factor": heave,
        "place_factor": place,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Frost depth of a site and depth of the base (GB 50007)",
        version="1.0.0",
        summary="Depth to which the ground of a site freezes, from the standard frost depth and the soil, frost heave and surroundings, and the smallest depth of the base.",
        keywords=(
            "frost depth",
            "frost heave",
            "freezing depth",
            "frost line",
            "seasonal frost",
            "冻结深度",
            "冻深",
            "季节性冻土",
            "冻胀",
            "基础最小埋深",
            "GB 50007",
        ),
        inputs=(
            positive(
                "standard_frost_depth",
                "Standard frost depth of the place, from the map in Appendix F or the local code.",
                "m",
                "z_0",
            ),
            Param(
                "soil",
                "Soil in the frozen zone.",
                kind="choice",
                choices=("clay", "silt_or_fine_sand", "medium_to_gravelly_sand", "coarse_stones"),
            ),
            Param(
                "frost_heave",
                "Class of the frost heave of the soil, from Table G.0.1.",
                kind="choice",
                choices=("none", "weak", "medium", "strong", "very_strong"),
            ),
            Param(
                "surroundings",
                "Place of the site. City means the built-up area; the note to Table 5.1.7-3 sets it by the number of people.",
                kind="choice",
                choices=("open_country", "city_edge", "city"),
                default="open_country",
                default_reason="villages and open land give the deepest frost, the safe side",
            ),
            not_negative(
                "frozen_layer",
                "Thickness of frozen soil that may stay below the base, from local experience or Table G.0.2.",
                "m",
                "h_max",
                False,
                default=0.0,
                default_reason="the base lies below the frost",
            ),
        ),
        outputs=(
            Output("site_frost_depth", "Frost depth of the site.", "m", "z_d"),
            Output("least_depth", "Smallest depth of the base.", "m", "d_min"),
            Output("soil_factor", "Factor for the soil.", "1", "ψ_zs"),
            Output("heave_factor", "Factor for the frost heave.", "1", "ψ_zw"),
            Output("place_factor", "Factor for the surroundings.", "1", "ψ_ze"),
        ),
        formulas=(
            "z_d = z_0·ψ_zs·ψ_zw·ψ_ze",
            "ψ_zs = 1.00 clay, 1.20 silt and fine sand, 1.30 medium to gravelly sand, 1.40 stones",
            "ψ_zw = 1.00, 0.95, 0.90, 0.85, 0.80 from no to very strong heave",
            "ψ_ze = 1.00 open country, 0.95 city edge, 0.90 city",
            "d_min = z_d − h_max",
        ),
        assumptions=("The standard frost depth holds for bare, flat, open land with clay that does not heave.",),
        limitations=(
            SCOPE,
            "Not for permanently frozen ground.",
            "With a measured frost depth, use the thickness of the frozen layer less the heave of the surface instead.",
            "Frost that grips the sides of the footing needs its own measures (5.1.9).",
        ),
        sources=(
            gb50007("5.1.7 and 5.1.8, Tables 5.1.7-1 to 5.1.7-3", "Frost depth of the site and depth of the base."),
        ),
        related=("mechanical/C-1007",),
        formula=_formula,
    )
)
