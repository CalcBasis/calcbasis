"""mechanical/H-7102 — least thermal resistance of ground floors and basement walls to GB 50176."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB55016, dew_point, fraction, gb50176, saturation_pressure, scope_error, temperature

CALC_ID = "mechanical/H-7102"


GB_SOIL = gb50176(
    "Clauses 3.3.1, 5.4.1 to 5.4.4 and 5.5.1 to 5.5.4, table B.4.1-1, annex D.2",
    "Read for the allowed differences, the surface temperature and the least resistance. The values of table D.2 fit "
    "the formula only when the outer surface resistance of 0.04 m²·K/W is taken off as well.",
)


def allowed_difference(v, comfort: float) -> tuple[float, float]:
    """Dew point and allowed difference between the air and the inner surface."""
    inside = v["indoor_temperature"]
    if v["indoor_humidity"] <= 0.0:
        raise scope_error(CALC_ID, "dry air has no dew point.", "Give the relative humidity indoors.")
    dew = dew_point(CALC_ID, v["indoor_humidity"] * saturation_pressure(CALC_ID, inside))
    allowed = comfort if v["criterion"] == "comfort" else inside - dew
    if allowed < 1e-6:
        raise scope_error(CALC_ID, "the air indoors is saturated: any colder surface gets wet.", "Dry the air.")
    return dew, allowed


def _formula(v, ctx):
    inside, soil, ri = v["indoor_temperature"], v["soil_temperature"], v["inner_film"]
    dew, allowed = allowed_difference(v, 2.0 if v["element"] == "ground" else 4.0)
    surface = inside - allowed
    least = max((surface - soil) * ri / allowed, 0.0)
    out = {
        "dew_point": dew,
        "allowed_difference": allowed,
        "least_resistance": least,
        "least_surface_temperature": max(surface, min(soil, inside)),
    }
    if least == 0.0:
        ctx.warn("no_need", "The soil is warm enough: no insulation is needed for this.")
    actual = v["actual_resistance"]
    if actual is not None:
        if actual > 0.0:
            out["utilization"] = least / actual
        if actual + ri > 0.0:
            out["surface_temperature"] = (inside * actual + soil * ri) / (actual + ri)
        if actual < least * (1.0 - 1e-9):
            ctx.warn("not_met", "The resistance is smaller than the least value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least thermal resistance of a ground floor or basement wall (GB 50176)",
        version="1.0.0",
        summary=(
            "Least resistance of floors and walls that touch the soil, so that their inner surface stays free of "
            "condensation or comfortably warm, and the surface temperature as designed."
        ),
        keywords=(
            "GB 50176 ground floor resistance",
            "basement wall insulation",
            "floor condensation soil",
            "floor surface temperature",
            "soil contact insulation",
            "地面热阻最小值",
            "地下室外墙热阻",
            "地面防结露",
            "地面保温",
            "土体接触面温度",
        ),
        inputs=(
            Param(
                "element",
                "Floor on the ground, or basement wall deeper than 0.5 m.",
                kind="choice",
                choices=("ground", "basement_wall"),
            ),
            Param(
                "criterion",
                "What the inner surface must do: feel comfortable, or stay free of condensation.",
                kind="choice",
                choices=("comfort", "condensation"),
            ),
            temperature(
                "soil_temperature",
                "Temperature where the element meets the soil: mean of the coldest month, table A.0.1.",
                "θ_e",
            ),
            temperature(
                "indoor_temperature",
                "Indoor air temperature.",
                "t_i",
                required=False,
                default=18.0,
                default_reason="GB 50176-2016 clause 3.3.1: heated rooms in winter",
            ),
            fraction(
                "indoor_humidity",
                "Relative humidity indoors, for the dew point.",
                "φ_i",
                required=False,
                default=0.6,
                default_reason="GB 55016-2021 clause 4.4.2: check of surface condensation",
            ),
            Param(
                "inner_film",
                "Resistance of the inner surface R_i, table B.4.1-1.",
                unit="m**2*K/W",
                symbol="R_i",
                required=False,
                default=0.11,
                default_reason="GB 50176-2016 table B.4.1-1: walls, floors and flat ceilings",
                hard_min=0.0,
            ),
            Param(
                "actual_resistance",
                "Resistance of structure, insulation and finish as designed, for the check.",
                unit="m**2*K/W",
                symbol="R",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("dew_point", "Dew point of the indoor air.", "degC", "t_d"),
            Output(
                "allowed_difference", "Allowed difference between the air and the inner surface.", "delta_degC", "Δt_g"
            ),
            Output("least_resistance", "Least resistance.", "m**2*K/W", "R_g"),
            Output("least_surface_temperature", "Temperature of the inner surface with it.", "degC", "θ_g"),
            Output("utilization", "Least over actual resistance.", "1", "u"),
            Output("surface_temperature", "Temperature of the inner surface as designed.", "degC", "θ_i"),
        ),
        formulas=(
            ("Δt_g = 2 K (ground), 4 K (basement wall) for comfort (tables 5.4.1, 5.5.1); t_i − t_d for condensation"),
            "θ_g = t_i − Δt_g, not below θ_e",
            "R_g = (θ_g − θ_e)·R_i/Δt_g ≥ 0 (5.4.3, 5.5.3), u = R_g/R",
            "θ_i = (t_i·R + θ_e·R_i)/(R + R_i) (5.4.2, 5.5.2)",
        ),
        assumptions=("The resistance counts structure, insulation and finish only, not the soil (5.4.4, 5.5.4).",),
        limitations=(
            (
                "Table D.2 of the code gives 0.04 m²·K/W less than its own formula for the resistance; the formula is "
                "used here, which is on the safe side."
            ),
            "Basement walls down to 0.5 m count as outer walls, see mechanical/H-7101.",
        ),
        sources=(
            GB_SOIL,
            GB55016,
        ),
        related=(
            "mechanical/H-7101",
            "mechanical/H-7001",
        ),
        formula=_formula,
    )
)
