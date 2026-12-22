"""mechanical/L-5404 — temperature of a building element, EN 1991-1-5 clause 5 and Annex D."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_accidental import en1991_1_5

CALC_ID = "mechanical/L-5404"

INNER = {"summer": 20.0, "winter": 25.0}  # Table 5.1
# solar effect by (faces south-west or horizontal, surface), Table 5.2
SOLAR = {
    "north_east": {"bright_light": 0.0, "light_coloured": 2.0, "dark": 4.0},
    "south_west_or_horizontal": {"bright_light": 18.0, "light_coloured": 30.0, "dark": 42.0},
}
GROUND = {  # Table 5.3
    "summer": {"underground_less_than_1_m": 8.0, "underground_more_than_1_m": 5.0},
    "winter": {"underground_less_than_1_m": -5.0, "underground_more_than_1_m": -3.0},
}


def _formula(v, ctx):
    season = v["season"]
    inner = v["inner_temperature"] if v["inner_temperature"] is not None else INNER[season]
    if v["location"] == "above_ground":
        outer = v["air_temperature"]
        if outer is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: above ground, air_temperature is needed.",
                hint="T_max for summer, T_min for winter; see mechanical/L-5403.",
            )
        if season == "summer":
            if v["surface"] is None or v["orientation"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: in summer, surface and orientation are needed for the solar effect.",
                    hint="A dark roof is dark and south_west_or_horizontal.",
                )
            outer += SOLAR[v["orientation"]][v["surface"]]
    else:
        outer = GROUND[season][v["location"]]
    out = {"inner_environment": inner, "outer_environment": outer}
    layers = v["layers"]
    if layers:
        resistances = [r["thickness"] / 1000.0 / r["conductivity"] for r in layers]
        total = v["inner_surface_resistance"] + sum(resistances) + v["outer_surface_resistance"]
        index = int(v["layer_number"])
        if index > len(layers):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: layer_number {index} is larger than the number of layers, {len(layers)}.",
                hint="Layers count from the inner surface.",
            )
        before = v["inner_surface_resistance"] + sum(resistances[: index - 1])
        warm = inner - before / total * (inner - outer)
        cool = inner - (before + resistances[index - 1]) / total * (inner - outer)
        mean = 0.5 * (warm + cool)
        out |= {
            "layer_inner_face": warm,
            "layer_outer_face": cool,
            "temperature_difference": cool - warm,
            "total_resistance": total,
        }
    else:
        mean = 0.5 * (inner + outer)
    return {
        "mean_temperature": mean,
        "uniform_component": mean - v["initial_temperature"],
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Temperature of a building element (EN 1991-1-5)",
        version="1.0.0",
        summary="Outer and inner environment temperatures with solar radiation, the temperature profile through a layered wall or roof and the uniform temperature component of an element, by EN 1991-1-5 clause 5 and Annex D.",
        keywords=(
            "EN 1991-1-5",
            "thermal actions on buildings",
            "solar radiation",
            "surface colour",
            "uniform temperature component",
            "temperature profile",
            "dark roof temperature",
            "欧标构件温度",
            "太阳辐射表面温度",
            "屋面外表面温度",
            "墙体温度分布",
        ),
        inputs=(
            Param("season", "summer or winter.", kind="choice", choices=tuple(INNER)),
            Param(
                "location",
                "Above ground, or underground by depth.",
                kind="choice",
                choices=("above_ground", *GROUND["summer"]),
                default="above_ground",
                default_reason="Most elements.",
            ),
            Param(
                "air_temperature",
                "Shade air temperature: the maximum for summer, the minimum for winter.",
                unit="degC",
                symbol="T_air",
                hard_min=-80.0,
                hard_max=70.0,
                required=False,
            ),
            Param(
                "surface",
                "Colour of the outer surface, relative absorptivity 0.5, 0.7 or 0.9. Summer only.",
                kind="choice",
                choices=tuple(SOLAR["north_east"]),
                required=False,
            ),
            Param(
                "orientation",
                "Direction the surface faces. Summer only.",
                kind="choice",
                choices=tuple(SOLAR),
                required=False,
            ),
            Param(
                "inner_temperature",
                "Temperature of the inner environment. Without it 20 °C in summer and 25 °C in winter.",
                unit="degC",
                symbol="T_in",
                hard_min=-80.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "initial_temperature",
                "Temperature of the element when it was restrained.",
                unit="degC",
                symbol="T_0",
                hard_min=-80.0,
                hard_max=100.0,
                default=10.0,
                default_reason="A.1(3) Note, when nothing else is known.",
            ),
            Param(
                "layers",
                "Layers from the inner to the outer surface, for the temperature profile.",
                kind="table",
                fields=(
                    Param("thickness", "Thickness.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "conductivity",
                        "Thermal conductivity.",
                        unit="W/(m*K)",
                        symbol="λ",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=20,
                required=False,
            ),
            Param(
                "layer_number",
                "Layer to report, counted from the inner surface.",
                kind="quantity",
                symbol="i",
                whole=True,
                hard_min=1,
                hard_max=20,
                default=1,
                default_reason="Innermost layer.",
            ),
            Param(
                "inner_surface_resistance",
                "Thermal resistance at the inner surface, 0.10 to 0.17.",
                unit="m^2*K/W",
                symbol="R_in",
                hard_min=0.0,
                hard_max=1.0,
                default=0.13,
                default_reason="Inside the range 0.10 to 0.17 of Annex D.",
            ),
            Param(
                "outer_surface_resistance",
                "Thermal resistance at the outer surface.",
                unit="m^2*K/W",
                symbol="R_out",
                hard_min=0.0,
                hard_max=1.0,
                default=0.04,
                default_reason="Annex D, all orientations.",
            ),
        ),
        outputs=(
            Output("mean_temperature", "Mean temperature of the element, or of the chosen layer.", "degC", "T"),
            Output("uniform_component", "Uniform temperature component.", "delta_degC", "ΔT_u"),
            Output("outer_environment", "Temperature of the outer environment.", "degC", "T_out"),
            Output("inner_environment", "Temperature of the inner environment.", "degC", "T_in,used"),
            Output("layer_inner_face", "Temperature at the inner face of the layer.", "degC", "T_1"),
            Output("layer_outer_face", "Temperature at the outer face of the layer.", "degC", "T_2"),
            Output("temperature_difference", "Outer face minus inner face of the layer.", "delta_degC", "ΔT_M"),
            Output("total_resistance", "Total thermal resistance.", "m^2*K/W", "R_tot"),
        ),
        formulas=(
            "T_out = T_air + solar effect in summer, T_air in winter",
            "T(x) = T_in − (R(x)/R_tot) (T_in − T_out)",
            "R_tot = R_in + Σ h_i/λ_i + R_out",
            "T = (T_in + T_out)/2 for one layer without a profile, or the mean of the chosen layer",
            "ΔT_u = T − T_0",
        ),
        assumptions=(
            "Steady heat flow without thermal bridges.",
            "Without layers the mean of the inner and outer environment is used (5.3(1) Note 2).",
        ),
        limitations=(
            "The solar effects and ground temperatures are recommended for latitudes 45°N to 55°N.",
            "Bridges have their own rules in clause 6.",
        ),
        sources=(
            en1991_1_5(
                "5.2(5), 5.3, Tables 5.1 to 5.3; Annex D, expressions (D.1) to (D.3)",
                "Solar effects 0, 2, 4 °C facing north-east and 18, 30, 42 °C facing south-west or horizontal; ground 8, 5, −5, −3 °C.",
            ),
        ),
        related=(
            "mechanical/L-5403",
            "mechanical/L-5402",
            "mechanical/L-5405",
        ),
        formula=_formula,
    )
)
