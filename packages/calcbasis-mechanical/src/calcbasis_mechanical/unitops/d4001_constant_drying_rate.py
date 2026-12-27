"""mechanical/D-4001 — drying rate of a wet surface in the constant rate period."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import (
    ALTITUDE,
    COMPANION_DRYING,
    IF97,
    INFLIBNET,
    PRESSURE,
    PSYCHROLIB,
    air_inputs,
    air_pressure,
    humidity_from,
    latent_heat,
    one_of,
    positive,
    scope_error,
    volume,
    wet_bulb,
)

CALC_ID = "mechanical/D-4001"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t, w = humidity_from(CALC_ID, v, "air_", pressure)
    surface = wet_bulb(t, w, pressure)
    if surface < 0.01 or t - surface < 1e-6:
        raise scope_error(
            CALC_ID,
            "the air is saturated, or so cold that the surface freezes: nothing dries this way.",
            "Heat the air first, see mechanical/D-1008.",
        )
    out = {"surface_temperature": surface}
    if one_of(CALC_ID, v, ("air_velocity", "heat_transfer_coefficient")) == "air_velocity":
        flux = v["air_velocity"] * 3600.0 * (1.0 + w) / volume(t, w, pressure)
        out["mass_velocity"] = flux
        out["coefficient"] = 0.0204 * flux**0.8
        if not (2450.0 <= flux <= 29300.0 and 45.0 <= t <= 150.0):
            ctx.warn("outside_range", "The mass velocity or the temperature lies outside the range of the relation.")
    else:
        out["coefficient"] = v["heat_transfer_coefficient"]
    heat = latent_heat(surface)
    out["drying_rate"] = out["coefficient"] * (t - surface) * 3.6 / heat
    out["heat_flux"] = out["coefficient"] * (t - surface) / 1000.0
    out["latent_heat"] = heat
    if v["area"] is not None:
        out["evaporation"] = out["drying_rate"] * v["area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Drying rate in the constant rate period",
        version="1.0.1",
        summary=(
            "Water that evaporates per area from a wet surface in an air stream. The surface takes the wet bulb "
            "temperature, and the heat from the air sets the rate. The coefficient follows from the velocity of "
            "air along the surface or is given."
        ),
        keywords=(
            "constant rate drying",
            "drying rate",
            "constant drying period",
            "evaporation from wet surface",
            "heat transfer coefficient drying tray",
            "tray dryer rate",
            "恒速干燥",
            "干燥速率",
            "恒速段",
            "湿表面蒸发",
            "盘架干燥速率",
        ),
        inputs=(
            *air_inputs("air_", "drying air", "_a"),
            positive(
                "air_velocity",
                "Velocity of air that flows along the surface. Give this or the coefficient.",
                "m/s",
                "u",
                required=False,
            ),
            positive(
                "heat_transfer_coefficient",
                "Heat transfer coefficient, for other directions of flow or with radiation.",
                "W/(m**2*K)",
                "h_g",
                required=False,
            ),
            positive("area", "Wet surface that dries.", "m**2", "A", required=False),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("drying_rate", "Water evaporated per area and hour.", "kg/(m**2*h)", "R_c"),
            Output("surface_temperature", "Temperature of the wet surface, the wet bulb temperature.", "degC", "t_s"),
            Output("coefficient", "Heat transfer coefficient used.", "W/(m**2*K)", "h_c"),
            Output("mass_velocity", "Mass velocity of the air.", "kg/(m**2*h)", "G"),
            Output("heat_flux", "Heat to the surface.", "kW/m**2", "q_A"),
            Output("latent_heat", "Latent heat at the surface.", "kJ/kg", "r_s"),
            Output("evaporation", "Water evaporated from the whole surface.", "kg/h", "m_w"),
        ),
        formulas=(
            "G = 3600·u·(1 + W_a)/v_a",
            "h_c = 0.0204·G^0.8 for G = 2450 to 29300 kg/(m²·h) and 45 to 150 °C, or as given",
            "t_s = t_w(t_a, W_a), r_s = r(t_s)",
            "R_c = 3.6·h_c·(t_a − t_s)/r_s, q_A = h_c·(t_a − t_s)/1000",
            "m_w = R_c·A",
        ),
        assumptions=(
            (
                "The surface stays wet, and heat comes only from the air by convection. Heat from the tray or by "
                "radiation makes the surface warmer than the wet bulb."
            ),
        ),
        limitations=(
            (
                "The coefficient holds for air along a flat surface. Air that blows at the surface or through the "
                "material dries much faster."
            ),
            ("The rate falls once the surface is no longer wet, see mechanical/D-4004."),
        ),
        sources=(
            COMPANION_DRYING,
            INFLIBNET,
            PSYCHROLIB,
            IF97,
        ),
        related=(
            "mechanical/D-1001",
            "mechanical/D-4004",
            "mechanical/D-4101",
        ),
        formula=_formula,
    )
)
