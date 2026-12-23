"""mechanical/D-4011 — heat transfer coefficient from drying air to a wet surface."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import (
    AIR_FILM,
    ALTITUDE,
    ASHRAE,
    IF97,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    humidity_from,
    latent_heat,
    positive,
    scope_error,
    volume,
    wet_bulb,
)

CALC_ID = "mechanical/D-4011"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t, w = humidity_from(CALC_ID, v, "air_", pressure)
    speed = v["air_speed"]
    density = (1.0 + w) / volume(t, w, pressure)
    mass = density * speed * 3600.0  # kg/(m²·h) of moist air
    along = v["flow_direction"] == "along"
    if along:
        h = 0.0204 * mass**0.8
        fits = 2450.0 <= mass <= 29300.0 and 45.0 <= t <= 150.0
    else:
        h = 1.17 * mass**0.37
        fits = 3900.0 <= mass <= 19500.0
    if not fits:
        ctx.warn("outside_range", "The mass velocity or the temperature lies outside the range of the relation.")
    wet = wet_bulb(t, w, pressure)
    if wet < 0.01:
        raise scope_error(CALC_ID, "the surface would freeze.", "Use warmer air.")
    heat = h * max(t - wet, 0.0)  # W/m²
    return {
        "coefficient": h,
        "mass_velocity": mass,
        "air_density": density,
        "wet_bulb_result": wet,
        "heat_flux": heat,
        "drying_rate": heat * 3.6 / latent_heat(wet),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Air film coefficient for drying",
        version="1.0.0",
        summary=(
            "Heat transfer coefficient from drying air to a wet surface, for air that flows along it or strikes "
            "it at right angles, with the constant drying rate that follows."
        ),
        keywords=(
            "convective heat transfer coefficient drying",
            "air velocity and drying rate",
            "parallel flow over tray",
            "impingement drying",
            "mass velocity",
            "对流传热系数",
            "干燥传热系数",
            "平行流",
            "垂直流",
            "恒速干燥速率",
        ),
        inputs=(
            Param(
                "flow_direction",
                "Air along the surface, or at right angles to it.",
                kind="choice",
                choices=("along", "across"),
                required=True,
            ),
            *air_inputs("air_", "drying air", "_a"),
            PRESSURE,
            ALTITUDE,
            positive("air_speed", "Speed of the air.", "m/s", "v_a", hard_max=100.0),
        ),
        outputs=(
            Output("coefficient", "Heat transfer coefficient.", "W/(m**2*K)", "α"),
            Output("mass_velocity", "Mass velocity of the moist air.", "kg/(m**2*hour)", "G_a"),
            Output("air_density", "Density of the moist air.", "kg/m**3", "ρ_a"),
            Output("wet_bulb_result", "Wet bulb temperature, which a wet surface takes.", "degC", "t_w"),
            Output("heat_flux", "Heat to the wet surface.", "W/m**2", "j_q"),
            Output("drying_rate", "Constant drying rate by convection alone.", "kg/(m**2*hour)", "N_c"),
        ),
        formulas=(
            "G_a = 3600·ρ_a·v_a, ρ_a = (1 + W_a)/v(t_a, W_a)",
            "along the surface: α = 0.0204·G_a^0.8",
            "at right angles: α = 1.17·G_a^0.37",
            "j_q = α·(t_a − t_w)",
            "N_c = 3.6·j_q/r(t_w)",
        ),
        assumptions=(
            ("A flat, wet surface that is heated by the air only, so that it stays at the wet bulb temperature."),
            (
                "Along the surface the relation was given for 45 to 150 °C and 2450 to 29 300 kg/(m²·h), at right "
                "angles for 3900 to 19 500 kg/(m²·h)."
            ),
        ),
        limitations=(
            ("Radiation and heat through the tray add to the rate, see mechanical/D-4001."),
            ("The relations are for plain surfaces of usual size; a test on the product is better."),
        ),
        sources=(
            AIR_FILM,
            ASHRAE,
            PSYCHROLIB,
            IF97,
        ),
        related=(
            "mechanical/D-4001",
            "mechanical/D-4004",
            "mechanical/D-4301",
        ),
        formula=_formula,
    )
)
