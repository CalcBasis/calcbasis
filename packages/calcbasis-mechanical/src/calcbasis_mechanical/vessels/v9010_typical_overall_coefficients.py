"""mechanical/V-9010 — typical overall heat transfer coefficients of shell and tube exchangers."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9010"

SOURCE = Source(
    title="Coulson and Richardson's Chemical Engineering, Volume 6 (Sinnott), chapter 12, table of typical "
    "overall coefficients, shell and tube exchangers",
    license_status="method_cited",
    note="Typical ranges of the overall coefficient in W/(m²·K) for thirty-six pairs of fluids, restated in "
    "this project's own table. The book was not read: the values were taken from a public reproduction of "
    "the table (energiazero.org, 'Typical Heat Transfer Coefficients'), which names no source; its sections "
    "and numbers agree with the Coulson and Richardson table as remembered. The air-cooled, immersed coil "
    "and jacketed vessel parts of the book's table are not in that copy and are not included.",
)

# service -> (lower, upper) overall coefficient in W/(m2 K); names read hot side, then cold side
COEFFICIENTS = {
    "exchanger_water_water": (800.0, 1500.0),
    "exchanger_organic_solvents": (100.0, 300.0),
    "exchanger_light_oils": (100.0, 400.0),
    "exchanger_heavy_oils": (50.0, 300.0),
    "exchanger_reduced_crude_flashed_crude": (35.0, 150.0),
    "exchanger_regenerated_dea_foul_dea": (450.0, 650.0),
    "exchanger_gases_1atm": (5.0, 35.0),
    "exchanger_gases_200bar": (100.0, 300.0),
    "cooler_organic_solvents_water": (250.0, 750.0),
    "cooler_light_oils_water": (350.0, 700.0),
    "cooler_heavy_oils_water": (60.0, 300.0),
    "cooler_reduced_crude_water": (75.0, 200.0),
    "cooler_gases_1atm_water": (5.0, 35.0),
    "cooler_gases_200bar_water": (150.0, 400.0),
    "cooler_gases_water": (20.0, 300.0),
    "cooler_organic_solvents_brine": (150.0, 500.0),
    "cooler_water_brine": (600.0, 1200.0),
    "cooler_gases_brine": (15.0, 250.0),
    "heater_steam_water": (1500.0, 4000.0),
    "heater_steam_organic_solvents": (500.0, 1000.0),
    "heater_steam_light_oils": (300.0, 900.0),
    "heater_steam_heavy_oils": (60.0, 450.0),
    "heater_steam_gases": (30.0, 300.0),
    "heater_hot_oil_heavy_oils": (50.0, 300.0),
    "heater_hot_oil_gases": (20.0, 200.0),
    "heater_flue_gases_steam": (30.0, 100.0),
    "heater_flue_gases_hydrocarbon_vapours": (30.0, 100.0),
    "condenser_aqueous_vapours_water": (1000.0, 1500.0),
    "condenser_organic_vapours_water": (700.0, 1000.0),
    "condenser_refinery_hydrocarbons_water": (400.0, 550.0),
    "condenser_vapours_with_noncondensables_water": (500.0, 700.0),
    "condenser_vacuum_water": (200.0, 500.0),
    "vaporiser_steam_aqueous_solutions": (1000.0, 1500.0),
    "vaporiser_steam_light_organics": (900.0, 1200.0),
    "vaporiser_steam_heavy_organics": (600.0, 900.0),
    "vaporiser_hot_oil_refinery_hydrocarbons": (250.0, 550.0),
}


def _formula(v, ctx):
    low, high = COEFFICIENTS[v["service"]]
    out = {"overall_coefficient_low": low, "overall_coefficient_high": high}
    duty, dt = v["heat_duty"], v["mean_temperature_difference"]
    if (duty is None) != (dt is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give heat_duty and mean_temperature_difference together, or neither.",
            hint="With both, the range of area the typical coefficients imply is returned.",
        )
    if duty is not None:
        out["area_high"] = duty * 1000.0 / (low * dt)
        out["area_low"] = duty * 1000.0 / (high * dt)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Typical overall heat transfer coefficients (shell and tube)",
        version="1.0.0",
        summary=(
            "Typical range of the overall heat transfer coefficient of a shell and tube exchanger for thirty-six "
            "hot and cold fluid pairs, as given in Coulson and Richardson, with the area range it implies for a "
            "duty and mean temperature difference."
        ),
        keywords=(
            "typical overall heat transfer coefficient",
            "typical U values",
            "U value table",
            "first estimate of U",
            "preliminary heat exchanger area",
            "典型总传热系数",
            "总传热系数经验值",
            "K值经验值",
            "传热系数范围",
        ),
        inputs=(
            Param(
                "service",
                "Kind of exchanger and fluids, hot side first: exchanger (no phase change), cooler, heater, "
                "condenser or vaporiser.",
                kind="choice",
                choices=tuple(COEFFICIENTS),
            ),
            Param(
                "heat_duty",
                "Heat duty (optional, with mean_temperature_difference).",
                unit="kW",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mean_temperature_difference",
                "Corrected mean temperature difference (optional, with heat_duty).",
                unit="delta_degC",
                symbol="ΔT_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("overall_coefficient_low", "Lower end of the typical range.", "W/(m**2*K)", "U_min"),
            Output("overall_coefficient_high", "Upper end of the typical range.", "W/(m**2*K)", "U_max"),
            Output("area_high", "Area with the lower coefficient.", "m**2", "A_max"),
            Output("area_low", "Area with the upper coefficient.", "m**2", "A_min"),
        ),
        formulas=("A_max = Q/(U_min·ΔT_m), A_min = Q/(U_max·ΔT_m)",),
        assumptions=("Ordinary fluids, velocities and fouling; the ranges include usual fouling resistances.",),
        limitations=(
            "A starting value for preliminary sizing only; the coefficient of a design comes from the film "
            "coefficients and fouling resistances (V-9008).",
            "Air-cooled exchangers, coils and jacketed vessels are not in the table.",
        ),
        sources=(SOURCE,),
        related=("mechanical/V-9013", "mechanical/V-9008", "mechanical/V-9009", "mechanical/V-9002"),
        formula=_formula,
    )
)
