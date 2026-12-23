"""mechanical/D-4012 — drying time with air through the bed."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    IF97,
    PRESSURE,
    PSYCHROLIB,
    THROUGH_BED,
    air_inputs,
    air_pressure,
    humidity_from,
    latent_heat,
    positive,
    scope_error,
    share,
    wet_bulb,
)

CALC_ID = "mechanical/D-4012"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    t1, w1 = humidity_from(CALC_ID, v, "air_", pressure)
    tw = wet_bulb(t1, w1, pressure)
    if t1 - tw < 1e-6 or tw < 0.01:
        raise scope_error(CALC_ID, "this air takes up no water, or it would freeze.", "Use warmer or drier air.")
    x1, xc, x2, xe = (v[k] for k in ("initial_moisture", "critical_moisture", "final_moisture", "equilibrium_moisture"))
    if not xe < x2 < x1 or xc <= xe:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the moistures must fall from the start over the end to the equilibrium.",
            hint="All of them are kg of water per kg of dry solid.",
        )
    flux, depth = v["air_mass_velocity"], v["bed_depth"] / 1000.0  # kg/(m²·s) of dry air, m
    voids, size = v["bed_voidage"], v["particle_size"] / 1000.0
    if voids >= 1.0:
        raise scope_error(CALC_ID, "a bed without solid has no surface.", "Give the voids between the particles.")
    surface = 6.0 * (1.0 - voids) / size  # m²/m³
    heat = 1000.0 * (1.006 + 1.86 * w1)  # J/(kg·K)
    units = v["coefficient"] * surface * depth / (flux * heat)
    used = -math.expm1(-units)
    out_temperature = t1 - (t1 - tw) * used
    r = latent_heat(tw)
    rate = flux * heat / 1000.0 * (t1 - tw) * used / r * 3600.0  # kg/(m²·h)
    load = v["dry_bulk_density"] * depth
    top = max(x1, xc)
    constant = load * max(x1 - xc, 0.0) / rate
    start = min(x1, xc)
    falling = load * (xc - xe) / rate * math.log((start - xe) / (x2 - xe)) if x2 < xc else 0.0
    if x2 >= xc:
        constant = load * (top - x2) / rate
    return {
        "drying_time": constant + falling,
        "constant_time": constant,
        "falling_time": falling,
        "evaporation_rate": rate,
        "air_outlet_temperature": out_temperature,
        "wet_bulb_result": tw,
        "transfer_units": units,
        "air_use": used,
        "surface_per_volume": surface,
        "dry_load": load,
        "water_removed": load * (x1 - x2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Drying time with air blown through a bed",
        version="1.0.0",
        summary=(
            "Time to dry a bed of particles, pellets or flakes with air that flows through it, for the constant "
            "and the falling rate, with the share of the air's heat that is used."
        ),
        keywords=(
            "through circulation drying",
            "through flow dryer",
            "packed bed drying",
            "perforated belt dryer",
            "drying time",
            "number of transfer units",
            "穿流干燥",
            "穿流带式干燥",
            "料层通风干燥",
            "透气干燥",
            "干燥时间",
        ),
        inputs=(
            *air_inputs("air_", "air before the bed", "_1"),
            PRESSURE,
            ALTITUDE,
            positive("air_mass_velocity", "Mass flow of dry air per area of the bed.", "kg/(m**2*s)", "G_A"),
            positive(
                "coefficient",
                "Heat transfer coefficient between the air and the particles, from a test or a correlation for beds.",
                "W/(m**2*K)",
                "α",
            ),
            positive(
                "particle_size",
                "Diameter of the particles, or of the ball with the same surface per volume.",
                "mm",
                "d_p",
            ),
            share("bed_voidage", "Voids of the bed.", "ε"),
            positive("bed_depth", "Depth of the bed.", "mm", "z"),
            positive("dry_bulk_density", "Dry solid per volume of the bed.", "kg/m**3", "ρ_b"),
            Param(
                "initial_moisture",
                "Moisture at the start, kg of water per kg of dry solid.",
                unit="1",
                symbol="X_1",
                hard_min=0.0,
            ),
            Param(
                "critical_moisture",
                "Moisture at which the rate begins to fall, per kg of dry solid.",
                unit="1",
                symbol="X_c",
                hard_min=0.0,
            ),
            Param("final_moisture", "Moisture wanted, per kg of dry solid.", unit="1", symbol="X_2", hard_min=0.0),
            Param(
                "equilibrium_moisture",
                "Moisture in balance with the air, per kg of dry solid.",
                unit="1",
                symbol="X_e",
                required=False,
                default=0.0,
                default_reason="no bound water left",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("drying_time", "Drying time.", "hour", "t_d"),
            Output("constant_time", "Time at the constant rate.", "hour", "t_c"),
            Output("falling_time", "Time at the falling rate.", "hour", "t_f"),
            Output(
                "evaporation_rate",
                "Water evaporated per area of the bed and hour at the constant rate.",
                "kg/(m**2*hour)",
                "R_c",
            ),
            Output("air_outlet_temperature", "Temperature of the air behind the wet bed.", "degC", "t_2"),
            Output("wet_bulb_result", "Wet bulb temperature of the air.", "degC", "t_w"),
            Output("transfer_units", "Number of heat transfer units of the bed.", "1", "N_t"),
            Output("air_use", "Share of the possible cooling of the air that is reached.", "1", "y_a"),
            Output("surface_per_volume", "Surface of the particles per volume of the bed.", "1/m", "a"),
            Output("dry_load", "Dry solid per area of the bed.", "kg/m**2", "m_A"),
            Output("water_removed", "Water removed per area of the bed.", "kg/m**2", "m_w"),
        ),
        formulas=(
            "a = 6·(1 − ε)/(d_p/1000), m_A = ρ_b·z/1000",
            "N_t = α·a·z/1000/[1000·G_A·(1.006 + 1.86·W_1)], y_a = 1 − exp(−N_t)",
            "t_2 = t_1 − (t_1 − t_w)·y_a",
            "R_c = 3600·G_A·(1.006 + 1.86·W_1)·(t_1 − t_w)·y_a/r(t_w)",
            "t_c = m_A·(X_1 − X_c)/R_c",
            "t_f = m_A·(X_c − X_e)/R_c·ln[(X_c − X_e)/(X_2 − X_e)]",
            "t_d = t_c + t_f, m_w = m_A·(X_1 − X_2)",
        ),
        assumptions=(
            ("The surface of the particles stays at the wet bulb temperature at the constant rate."),
            (
                "Below the critical moisture the rate of the whole bed falls in proportion to the moisture above "
                "equilibrium."
            ),
        ),
        limitations=(
            (
                "A deep bed dries in a front: the inlet side is dry long before the outlet side, so the time is a "
                "mean for beds with few transfer units. For grain bins see mechanical/D-4306."
            ),
            ("The air must not lift the particles; check with mechanical/S-6303."),
        ),
        sources=(
            THROUGH_BED,
            IF97,
            ASHRAE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-4004",
            "mechanical/D-4303",
            "mechanical/D-4306",
            "mechanical/S-6301",
            "mechanical/S-6303",
        ),
        formula=_formula,
    )
)
