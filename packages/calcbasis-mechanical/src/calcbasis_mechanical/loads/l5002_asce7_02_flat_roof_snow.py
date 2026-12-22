"""mechanical/L-5002 — flat roof snow load, ASCE 7-02 7.3 and 7.10."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import HALF_ON_12, OCCUPANCY, PSF, THERMAL, asce7_02, ridge_limit, warn_edition

CALC_ID = "mechanical/L-5002"

EXPOSURE = {  # Table 7-2: fully exposed, partially exposed, sheltered
    "A": (None, 1.1, 1.3),
    "B": (0.9, 1.0, 1.2),
    "C": (0.9, 1.0, 1.1),
    "D": (0.8, 0.9, 1.0),
    "above_treeline": (0.7, 0.8, None),
    "alaska_no_trees": (0.7, 0.8, None),
}
ROOF_EXPOSURE = ("fully_exposed", "partially_exposed", "sheltered")
MINIMUM_ANGLE = {"monoslope": 15.0, "curved": 10.0}


def minimum_applies(roof, slope, eave_to_ridge):
    """Low-slope roofs of 7.3.4."""
    if roof == "hip_or_gable":
        return slope <= ridge_limit(eave_to_ridge)
    return slope < MINIMUM_ANGLE[roof]


def _formula(v, ctx):
    ce = EXPOSURE[v["terrain"]][ROOF_EXPOSURE.index(v["roof_exposure"])]
    if ce is None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: Table 7-2 has no value for a {v['roof_exposure'].replace('_', ' ')} roof in this terrain.",
            hint="Terrain A has no fully exposed roofs; windswept and treeless areas have no sheltered roofs.",
        )
    if v["roof"] == "hip_or_gable" and v["eave_to_ridge"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a hip or gable roof needs eave_to_ridge.",
            hint="Give the horizontal distance W from eave to ridge; it decides whether the minimum load applies.",
        )
    ct, imp, pg = THERMAL[v["thermal"]], OCCUPANCY[v["occupancy_category"]], v["ground_snow_load"]
    equation = 0.7 * ce * ct * imp * pg
    flat = equation
    out = {"equation_load": equation, "exposure_factor": ce, "thermal_factor": ct, "importance_factor": imp}
    if minimum_applies(v["roof"], v["slope"], v["eave_to_ridge"]):
        minimum = imp * min(pg, 20.0 * PSF)
        out["minimum_load"] = minimum
        if minimum > equation:
            flat = minimum
            ctx.warn("minimum_governs", "The minimum load for low-slope roofs (7.3) governs.")
    if 0.0 < pg <= 0.96 and v["slope"] < HALF_ON_12:
        surcharge = max(0.0, 5.0 * PSF - (flat - equation))
        out["rain_on_snow"] = surcharge
        out["load_with_rain"] = flat + surcharge
        ctx.warn(
            "rain_on_snow",
            "Rain on snow (7.10) adds to the uniform load case only, not to drifts, sliding, unbalanced or partial loads.",
        )
    out["flat_roof_load"] = flat
    warn_edition(ctx)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flat roof snow load (ASCE 7-02)",
        version="1.0.0",
        summary="Flat roof snow load p_f of ASCE 7-02 from the ground snow load, with the exposure, thermal and importance factors, the minimum for low-slope roofs and the rain-on-snow surcharge.",
        keywords=(
            "ASCE 7-02",
            "flat roof snow load",
            "exposure factor Ce",
            "thermal factor Ct",
            "minimum snow load low slope",
            "rain on snow surcharge",
            "ground snow load pg",
            "美标雪荷载",
            "平屋面雪荷载",
            "暴露系数",
            "热力系数",
            "雨夹雪附加荷载",
        ),
        inputs=(
            Param(
                "ground_snow_load",
                "Ground snow load of the site.",
                unit="kN/m^2",
                symbol="p_g",
                hard_min=0.0,
                soft_max=15.0,
            ),
            Param(
                "terrain",
                "Terrain category A to D, windswept mountains above the treeline, or Alaska without trees within 2 miles.",
                kind="choice",
                choices=tuple(EXPOSURE),
            ),
            Param(
                "roof_exposure",
                "Roof exposure (Table 7-2): fully_exposed on all sides without shelter, sheltered tight among trees, else partially_exposed.",
                kind="choice",
                choices=ROOF_EXPOSURE,
            ),
            Param(
                "thermal",
                "Thermal condition (Table 7-3): C_t 1.0, 1.1, 1.2 or 0.85.",
                kind="choice",
                choices=tuple(THERMAL),
            ),
            Param(
                "occupancy_category",
                "Category of the building (Table 1-1): I low hazard, II ordinary, III many people, IV essential.",
                kind="choice",
                choices=tuple(OCCUPANCY),
            ),
            Param(
                "roof",
                "Roof shape, for the limit of the minimum load.",
                kind="choice",
                choices=("monoslope", "hip_or_gable", "curved"),
                default="monoslope",
                default_reason="Flat roof.",
            ),
            Param(
                "slope",
                "Roof slope; for a curved roof the angle of the line from eaves to crown.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=90.0,
                default=0.0,
                default_reason="Flat roof.",
            ),
            Param(
                "eave_to_ridge",
                "Hip or gable: horizontal distance from eave to ridge.",
                unit="m",
                symbol="W",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "flat_roof_load", "Flat roof snow load, not less than the minimum where it applies.", "kN/m^2", "p_f"
            ),
            Output("load_with_rain", "Uniform load case with rain on snow.", "kN/m^2", "p_f,r"),
            Output("equation_load", "Load of Eq. 7-1, before the minimum.", "kN/m^2", "p_f,1"),
            Output("minimum_load", "Minimum load for low-slope roofs.", "kN/m^2", "p_min"),
            Output("rain_on_snow", "Rain-on-snow surcharge.", "kN/m^2", "Δp_r"),
            Output("exposure_factor", "Exposure factor.", "1", "C_e"),
            Output("thermal_factor", "Thermal factor.", "1", "C_t"),
            Output("importance_factor", "Importance factor.", "1", "I"),
        ),
        formulas=(
            "p_f,1 = 0.7 C_e C_t I p_g",
            "p_min = I min(p_g, 20 lb/ft²)",
            "low slope: monoslope θ < 15°; hip or gable θ ≤ 70/W + 0.5 (W in ft); curved < 10°",
            "p_f = max(p_f,1, p_min) for low slopes, else p_f,1",
            "Δp_r = 5 lb/ft² − (p_f − p_f,1) ≥ 0 for 0 < p_g ≤ 20 lb/ft² and θ < 1/2 in. per ft",
        ),
        assumptions=(
            "The roof exposure holds for the whole life of the building.",
            "The US customary constants are used; the rounded SI values of the standard differ by less than 1 %.",
        ),
        limitations=(
            "The ground snow load is an input: read it from the map of the standard or from a site study.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
            "Drifts, sliding and unbalanced snow are separate load cases.",
        ),
        sources=(
            asce7_02(
                "7.3 with Eq. 7-1, 7.3.4, 7.10, Tables 7-2, 7-3 and 7-4; commentary C7.10",
                "Flat roof snow load, minimum values and rain-on-snow surcharge.",
            ),
        ),
        related=(
            "mechanical/L-5005",
            "mechanical/L-5008",
            "mechanical/L-5010",
        ),
        formula=_formula,
    )
)
