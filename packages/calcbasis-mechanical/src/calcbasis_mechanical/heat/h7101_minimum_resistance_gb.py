"""mechanical/H-7101 — least thermal resistance of walls and roofs to GB 50176."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB55016, dew_point, fraction, gb50176, positive, saturation_pressure, scope_error, temperature

CALC_ID = "mechanical/H-7101"


GB_LEAST = gb50176(
    "Clauses 3.3.1, 5.1.1 to 5.1.4 and 5.2.1 to 5.2.4, tables 5.1.4-1, 5.1.4-2 and B.4.1, annex D.1",
    "Read for the allowed differences, the least resistance and its corrections; table D.1 serves as verification.",
)
NEIGHBOUR = {"outdoor": 1.0, "unheated_with_windows": 0.8, "unheated_without_windows": 0.5}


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
    inside, outside = v["indoor_temperature"], v["outdoor_temperature"]
    dew, allowed = allowed_difference(v, 3.0 if v["element"] == "wall" else 4.0)
    ri, films, density = v["inner_film"], v["inner_film"] + v["outer_film"], v["density"]
    least = max((inside - outside) / allowed * ri - films, 0.0)
    by_density = 1.0 if density >= 1200.0 else 1.2 if density >= 800.0 else 1.3 if density >= 500.0 else 1.4
    corrected = by_density * NEIGHBOUR[v["neighbour"]] * least
    out = {
        "dew_point": dew,
        "allowed_difference": allowed,
        "least_resistance": least,
        "density_factor": by_density,
        "neighbour_factor": NEIGHBOUR[v["neighbour"]],
        "corrected_resistance": corrected,
    }
    if films + corrected > 0.0:
        out["largest_transmittance"] = 1.0 / (films + corrected)
    if least == 0.0:
        ctx.warn("no_need", "Even without insulation the inner surface is warm enough.")
    actual = v["actual_resistance"]
    if actual is not None:
        if actual > 0.0:
            out["utilization"] = corrected / actual
        if films + actual > 0.0:
            out["surface_temperature"] = inside - ri * (inside - outside) / (films + actual)
        if actual < corrected * (1.0 - 1e-9):
            ctx.warn("not_met", "The resistance is smaller than the least value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least thermal resistance of a wall or roof (GB 50176)",
        version="1.0.0",
        summary=(
            "Least resistance that keeps the inner surface of a wall, floor or roof free of condensation or "
            "comfortably warm, with the corrections for light construction and for unheated rooms next door."
        ),
        keywords=(
            "GB 50176 minimum thermal resistance",
            "minimum insulation condensation",
            "inner surface temperature limit",
            "light wall correction",
            "wall comfort temperature difference",
            "热阻最小值",
            "最小传热阻",
            "防结露热阻",
            "墙体保温设计",
            "密度修正系数",
            "温差修正系数",
        ),
        inputs=(
            Param("element", "Wall, or roof and floor.", kind="choice", choices=("wall", "roof")),
            Param(
                "criterion",
                "What the inner surface must do: feel comfortable, or stay free of condensation.",
                kind="choice",
                choices=("comfort", "condensation"),
            ),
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
            positive(
                "density",
                "Density of the element, for the factor ε_1.",
                "kg/m**3",
                "ρ",
                required=False,
                default=1200.0,
                default_reason="heavy construction, no correction",
            ),
            Param(
                "neighbour",
                "What lies behind the element: outdoor air, or an unheated room with or without windows to the outside.",
                kind="choice",
                choices=("outdoor", "unheated_with_windows", "unheated_without_windows"),
                required=False,
                default="outdoor",
                default_reason="outer wall or roof",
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
            Param(
                "actual_resistance",
                "Resistance R of the element as designed, for the check.",
                unit="m**2*K/W",
                symbol="R",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("dew_point", "Dew point of the indoor air.", "degC", "t_d"),
            Output(
                "allowed_difference", "Allowed difference between the air and the inner surface.", "delta_degC", "Δt_w"
            ),
            Output("least_resistance", "Least resistance before the corrections.", "m**2*K/W", "R_n"),
            Output("density_factor", "Factor for the density.", "1", "ε_1"),
            Output("neighbour_factor", "Factor for the neighbour.", "1", "ε_2"),
            Output("corrected_resistance", "Least resistance with the corrections.", "m**2*K/W", "R_w"),
            Output("largest_transmittance", "Coefficient K that belongs to it.", "W/(m**2*K)", "K_x"),
            Output("utilization", "Least over actual resistance.", "1", "u"),
            Output("surface_temperature", "Temperature of the inner surface as designed.", "degC", "θ_i"),
        ),
        formulas=(
            "Δt_w = 3 K (wall), 4 K (roof) for comfort (tables 5.1.1, 5.2.1); t_i − t_d for condensation",
            "R_n = (t_i − t_e)·R_i/Δt_w − (R_i + R_e) ≥ 0 (5.1.3, 5.2.3)",
            "ε_1 = 1.0 (ρ ≥ 1200), 1.2 (ρ ≥ 800), 1.3 (ρ ≥ 500), 1.4 (below)",
            "ε_2 = 1.0 (outdoor), 0.8 (unheated with windows), 0.5 (unheated without windows)",
            "R_w = ε_1·ε_2·R_n (5.1.4, 5.2.4), K_x = 1/(R_i + R_w + R_e), u = R_w/R",
            "θ_i = t_i − R_i·(t_i − t_e)/(R_i + R + R_e) (5.1.2)",
        ),
        assumptions=("The least value against condensation or discomfort, not the energy code.",),
        limitations=(
            "The energy codes ask for far more insulation; the greater of both governs.",
            "Bridges are colder than the flat wall and need their own check with mechanical/H-7301.",
            "The outdoor design temperature depends on the thermal inertia D (clause 3.2.2) and must be given.",
        ),
        sources=(
            GB_LEAST,
            GB55016,
        ),
        related=(
            "mechanical/H-7001",
            "mechanical/H-7102",
            "mechanical/H-7301",
        ),
        formula=_formula,
    )
)
