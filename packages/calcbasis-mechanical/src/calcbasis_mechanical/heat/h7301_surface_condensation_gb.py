"""mechanical/H-7301 — inner surface temperature and condensation check to GB 50176."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB55016, dew_point, fraction, gb50176, saturation_pressure, scope_error, temperature

CALC_ID = "mechanical/H-7301"


GB_SURFACE = gb50176(
    "Clauses 3.3.1, 3.4.16 and 7.2.1 to 7.2.3, tables B.4.1 and B.8",
    "Read for the surface temperature and the check; the saturation pressures of table B.8 agree with those used here "
    "within 0.2 %.",
)


def _formula(v, ctx):
    inside, outside = v["indoor_temperature"], v["outdoor_temperature"]
    ri, films = v["inner_film"], v["inner_film"] + v["outer_film"]
    if (v["resistance"] is None) == (v["bridge_temperature"] is None):
        raise CalcError(
            "missing_input" if v["resistance"] is None else "invalid_value",
            f"{CALC_ID}: give either the resistance or the bridge_temperature.",
            hint="The flat part goes by its resistance, a bridge by a calculated temperature.",
        )
    if v["indoor_humidity"] <= 0.0:
        raise scope_error(CALC_ID, "dry air has no dew point.", "Give the relative humidity indoors.")
    if v["bridge_temperature"] is not None:
        surface = v["bridge_temperature"]
    elif films + v["resistance"] <= 0.0:
        raise scope_error(CALC_ID, "the element has no resistance at all.", "Give the surface resistances.")
    else:
        surface = inside - ri * (inside - outside) / (films + v["resistance"])
    full = saturation_pressure(CALC_ID, inside)
    vapor, at_surface = v["indoor_humidity"] * full, saturation_pressure(CALC_ID, surface)
    dew = dew_point(CALC_ID, vapor)
    out = {
        "surface_temperature": surface,
        "dew_point": dew,
        "margin": surface - dew,
        "largest_humidity": min(at_surface / full, 1.0),
        "surface_humidity": min(vapor / at_surface, 1.0),
    }
    if inside > dew + 1e-9:
        out["least_resistance"] = max(ri * (inside - outside) / (inside - dew) - films, 0.0)
    if out["margin"] < 0.0:
        ctx.warn("condensation", "The surface is colder than the dew point: water condenses on it.")
    elif out["surface_humidity"] > 0.8:
        ctx.warn("mould", "The air at the surface is above 80 % relative humidity: mould can grow.")
    if outside >= 0.9:
        ctx.warn("not_required", "At 0.9 °C and above the code does not ask for this check.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Inner surface temperature and surface condensation (GB 50176)",
        version="1.0.0",
        summary=(
            "Temperature of the inner surface of a wall, roof or bridge in winter against the dew point of the "
            "room, and the highest humidity the room may have."
        ),
        keywords=(
            "GB 50176 condensation check",
            "inner surface temperature",
            "dew point wall surface",
            "mould thermal bridge check",
            "permissible indoor humidity",
            "内表面温度",
            "结露验算",
            "露点温度",
            "热桥结露",
            "墙面发霉",
        ),
        inputs=(
            temperature("outdoor_temperature", "Outdoor design temperature in winter, clause 3.2.2.", "t_e"),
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
                "resistance",
                "Resistance R of the element without its surfaces, from mechanical/H-7001.",
                unit="m**2*K/W",
                symbol="R",
                required=False,
                hard_min=0.0,
            ),
            temperature(
                "bridge_temperature",
                "Lowest inner surface temperature of a bridge from a two or three dimensional calculation, in place of the resistance.",
                "θ_b",
                required=False,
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
                "outer_film",
                "Resistance of the outer surface R_e, table B.4.1-2.",
                unit="m**2*K/W",
                symbol="R_e",
                required=False,
                default=0.04,
                default_reason="GB 50176-2016 table B.4.1-2: outer walls and roofs in winter",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("surface_temperature", "Temperature of the inner surface.", "degC", "θ_i"),
            Output("dew_point", "Dew point of the indoor air.", "degC", "t_d"),
            Output("margin", "Surface temperature minus dew point; negative means condensation.", "delta_degC", "Δt_d"),
            Output("largest_humidity", "Relative humidity indoors at which the surface starts to get wet.", "1", "φ_m"),
            Output("surface_humidity", "Relative humidity of the air right at the surface.", "1", "φ_s"),
            Output("least_resistance", "Resistance R at which the surface reaches the dew point.", "m**2*K/W", "R_d"),
        ),
        formulas=(
            "θ_i = t_i − R_i·(t_i − t_e)/(R_i + R + R_e) (3.4.16), or θ_b",
            "p_s(t_d) = φ_i·p_s(t_i)",
            "Δt_d = θ_i − t_d ≥ 0 (7.2.3)",
            "φ_m = p_s(θ_i)/p_s(t_i) ≤ 1, φ_s = φ_i·p_s(t_i)/p_s(θ_i)",
            "R_d = R_i·(t_i − t_e)/(t_i − t_d) − (R_i + R_e) ≥ 0",
        ),
        assumptions=("Steady heat flow. The vapour pressure is the same everywhere in the room.",),
        limitations=(
            "The check is required when the outdoor design temperature lies below 0.9 °C (7.2.1).",
            "Mould starts well below 100 % at the surface; free of condensation does not mean free of mould.",
        ),
        sources=(
            GB_SURFACE,
            GB55016,
        ),
        related=(
            "mechanical/H-7001",
            "mechanical/H-7101",
            "mechanical/H-7302",
            "mechanical/D-1002",
        ),
        formula=_formula,
    )
)
