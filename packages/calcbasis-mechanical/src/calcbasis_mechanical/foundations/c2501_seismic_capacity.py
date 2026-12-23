"""mechanical/C-2501 — Bearing capacity check in an earthquake (GB 50011)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50011, positive

CALC_ID = "mechanical/C-2501"
SCOPE = "Follows GB 50011-2010 (2016). GB 55002-2021 overrides it where the two differ."
GRANULAR = {
    "gravel": {"dense": 1.5, "medium": 1.3, "slightly_dense": 1.3},
    "coarse_or_medium_sand": {"dense": 1.5, "medium": 1.3, "slightly_dense": 1.3, "loose": 1.0},
    "fine_or_silty_sand": {"dense": 1.3, "medium": 1.3, "slightly_dense": 1.1, "loose": 1.0},
    "loess": {"hard": 1.3, "plastic": 1.1, "fluid_or_recent": 1.0},
}


def _formula(v, ctx):
    soil, state, fak = v["soil"], v["state"], v["characteristic_capacity"]
    if soil in GRANULAR:
        if state not in GRANULAR[soil]:
            raise CalcError(
                "missing_input" if state is None else "invalid_value",
                f"{CALC_ID}: {soil} needs one of these states: {', '.join(GRANULAR[soil])}.",
                hint="Take the density from mechanical/C-1103. The table has no row for loose gravel.",
            )
        factor = GRANULAR[soil][state]
    elif soil == "clay_or_silt":
        if fak is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: clay and silt need characteristic_capacity.",
                hint="It is f_ak, the value before the correction for width and depth.",
            )
        factor = 1.5 if fak >= 300.0 else 1.3 if fak >= 150.0 else 1.1 if fak >= 100.0 else 1.0
        if fak < 100.0:
            ctx.warn("soft_soil", "The table starts at 100 kPa. Weaker soil gets no increase here.")
    else:
        factor = 1.5 if soil == "rock" else 1.0
    capacity = factor * v["bearing_capacity"]
    mean, top = v["mean_pressure"], v["max_pressure"]
    if top < mean:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the highest pressure cannot be below the mean pressure.",
            hint="For an even load both are the same.",
        )
    slender = v["slenderness"] > 4.0
    allowed = 0.0 if slender else 15.0
    use = 100.0 * max(mean / capacity, top / (1.2 * capacity))
    if use > 100.0 + 1e-9:
        ctx.warn("overloaded", f"The soil is loaded to {use:.4g} % of its capacity in the earthquake.")
    if v["lift_off"] > allowed + 1e-9:
        ctx.warn(
            "lift_off",
            f"{v['lift_off']:g} % of the base lifts off; the code allows {allowed:g} % for this building.",
        )
    return {
        "utilization": use,
        "seismic_capacity": capacity,
        "factor": factor,
        "mean_use": 100.0 * mean / capacity,
        "edge_use": 100.0 * top / (1.2 * capacity),
        "allowed_lift_off": allowed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing capacity check in an earthquake (GB 50011)",
        version="1.0.0",
        summary="Raises the bearing capacity with the earthquake factor of the soil and checks the mean and the highest pressure and the part of the base that lifts off, after GB 50011.",
        keywords=(
            "seismic bearing capacity",
            "earthquake",
            "adjustment factor",
            "foundation check",
            "抗震承载力",
            "调整系数",
            "地基抗震",
            "零应力区",
            "GB 50011",
        ),
        inputs=(
            Param(
                "soil",
                "Soil below the base. mud_or_fill is mud, muddy soil and mixed fill.",
                kind="choice",
                choices=(
                    "rock",
                    "gravel",
                    "coarse_or_medium_sand",
                    "fine_or_silty_sand",
                    "clay_or_silt",
                    "loess",
                    "mud_or_fill",
                ),
            ),
            Param(
                "state",
                "Density of sand and gravel, or the state of loess. The other soils do not need it.",
                kind="choice",
                choices=("dense", "medium", "slightly_dense", "loose", "hard", "plastic", "fluid_or_recent"),
                required=False,
            ),
            positive(
                "characteristic_capacity",
                "Characteristic capacity before the correction for width and depth. Clay and silt need it.",
                "kPa",
                "f_ak",
                False,
            ),
            positive(
                "bearing_capacity", "Bearing capacity after this correction, as from mechanical/C-2101.", "kPa", "f_a"
            ),
            positive(
                "mean_pressure", "Mean pressure at the base with the earthquake, characteristic values.", "kPa", "p"
            ),
            positive("max_pressure", "Highest pressure at the edge with the earthquake.", "kPa", "p_max"),
            positive(
                "slenderness",
                "Height of the building over its width. Above 4, a tall building must not lift off.",
                "1",
                "h_b",
                False,
                default=1.0,
                default_reason="ordinary building, not slender",
            ),
            Param(
                "lift_off",
                "Part of the base area without pressure.",
                unit="percent",
                symbol="r_0",
                default=0.0,
                default_reason="pressure under the whole base",
                hard_min=0.0,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("utilization", "Larger of the two utilizations.", "percent", "η"),
            Output("seismic_capacity", "Bearing capacity in the earthquake.", "kPa", "f_aE"),
            Output("factor", "Factor for the earthquake.", "1", "ζ_a"),
            Output("mean_use", "Utilization by the mean pressure.", "percent", "η_p"),
            Output("edge_use", "Utilization by the highest pressure.", "percent", "η_m"),
            Output("allowed_lift_off", "Part of the base that may lift off.", "percent", "r_a"),
        ),
        formulas=(
            "f_aE = ζ_a·f_a, ζ_a from Table 4.2.3",
            "η_p = p/f_aE, η_m = p_max/(1.2·f_aE)",
            "η = max(η_p, η_m)",
            "r_a = 15 %, 0 for h_b > 4",
        ),
        assumptions=(
            "The pressures come from the characteristic combination with the earthquake, all partial factors 1.0.",
        ),
        limitations=(
            SCOPE,
            "Not for soil that liquefies. Check this first with mechanical/C-2502.",
            "The check without the earthquake is still needed; it can govern.",
            "Many low buildings on good ground need no such check, see 4.2.1 of the code.",
        ),
        sources=(gb50011("4.2.3 and 4.2.4, Table 4.2.3", "Factor for the earthquake and limits of the pressure."),),
        related=(
            "mechanical/C-2104",
            "mechanical/C-2101",
            "mechanical/C-2502",
            "mechanical/C-2001",
        ),
        formula=_formula,
    )
)
