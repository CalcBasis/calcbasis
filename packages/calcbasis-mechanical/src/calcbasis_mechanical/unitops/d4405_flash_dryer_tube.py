"""mechanical/D-4405 — diameter of the tube of a pneumatic dryer."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    ASHRAE,
    BALANCE,
    PRESSURE,
    PSYCHROLIB,
    air_pressure,
    positive,
    saturated_humidity,
    scope_error,
    volume,
)

CALC_ID = "mechanical/D-4405"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    air, w1, water = v["dry_air_flow"], v["inlet_humidity"], v["evaporation"]
    t1, t2 = v["air_inlet_temperature"], v["air_outlet_temperature"]
    if t2 >= t1:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the air must leave colder than it enters.", hint="Swap the temperatures."
        )
    w2 = w1 + water / air
    if w2 > saturated_humidity(t2, pressure):
        raise scope_error(CALC_ID, "the air would leave oversaturated.", "Use more air or a hotter outlet.")
    inlet, outlet = air * volume(t1, w1, pressure), air * volume(t2, w2, pressure)
    smallest = min(inlet, outlet)
    needed = v["terminal_velocity"] + v["excess_velocity"]
    exact = 1000.0 * (4.0 * smallest / (3600.0 * math.pi * needed)) ** 0.5
    chosen = exact if v["tube_diameter"] is None else v["tube_diameter"]
    area = math.pi / 4.0 * (chosen / 1000.0) ** 2
    slow, fast = smallest / (3600.0 * area), max(inlet, outlet) / (3600.0 * area)
    if slow <= v["terminal_velocity"]:
        raise scope_error(
            CALC_ID,
            f"in this tube the air slows down to {slow:.4g} m/s and drops the largest particles.",
            f"Use a tube of at most {exact:.4g} mm.",
        )
    if chosen > exact * (1.0 + 1e-9):
        ctx.warn("small_margin", "The velocity margin over the largest particles is smaller than asked for.")
    solid = v["dry_solid_flow"]
    out = {
        "greatest_diameter": exact,
        "lowest_velocity": slow,
        "highest_velocity": fast,
        "inlet_volume_flow": inlet,
        "outlet_volume_flow": outlet,
        "outlet_humidity": w2,
        "solid_loading": solid / air,
        "particle_velocity": slow - v["terminal_velocity"],
    }
    if v["tube_length"] is not None:
        out["contact_time"] = v["tube_length"] / (slow - v["terminal_velocity"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic (flash) dryer: tube diameter and velocity",
        version="1.0.0",
        summary=(
            "Greatest tube diameter of a pneumatic conveying dryer that still lifts the largest particles where "
            "the gas is slowest, with the velocities, the loading and the contact time."
        ),
        keywords=(
            "flash dryer",
            "pneumatic conveying dryer",
            "dryer tube diameter",
            "gas velocity",
            "terminal velocity",
            "solids loading",
            "气流干燥器",
            "气流干燥管",
            "管径",
            "气速",
            "带出速度",
            "固气比",
        ),
        inputs=(
            PRESSURE,
            ALTITUDE,
            positive("dry_air_flow", "Dry air, from mechanical/D-4101.", "kg/h", "G"),
            Param("inlet_humidity", "Water in the hot air, per kg of dry air.", unit="1", symbol="W_1", hard_min=0.0),
            positive("evaporation", "Water evaporated.", "kg/h", "m_v"),
            positive("dry_solid_flow", "Dry solid.", "kg/h", "G_s"),
            Param(
                "air_inlet_temperature",
                "Temperature of the hot air.",
                unit="degC",
                symbol="t_1",
                hard_min=0.01,
                hard_max=900.0,
            ),
            Param(
                "air_outlet_temperature",
                "Temperature of the air behind the dryer.",
                unit="degC",
                symbol="t_2",
                hard_min=0.01,
                hard_max=199.0,
            ),
            positive(
                "terminal_velocity",
                "Settling velocity of the largest wet particles in the gas, from mechanical/S-1001.",
                "m/s",
                "u_t",
            ),
            positive(
                "excess_velocity", "Velocity of the gas above the settling velocity at the slowest place.", "m/s", "u_x"
            ),
            positive("tube_diameter", "Inner diameter of the tube chosen.", "mm", "d_i", required=False),
            positive("tube_length", "Length of the vertical tube.", "m", "L", required=False),
        ),
        outputs=(
            Output("greatest_diameter", "Greatest inner diameter of the tube.", "mm", "d_max"),
            Output("lowest_velocity", "Lowest gas velocity in the tube.", "m/s", "u_1"),
            Output("highest_velocity", "Highest gas velocity in the tube.", "m/s", "u_2"),
            Output("inlet_volume_flow", "Volume flow at the inlet.", "m**3/h", "Q_1"),
            Output("outlet_volume_flow", "Volume flow at the outlet.", "m**3/h", "Q_2"),
            Output("outlet_humidity", "Water in the air at the outlet, per kg of dry air.", "1", "W_2"),
            Output("solid_loading", "Dry solid per kg of dry air.", "1", "R_s"),
            Output("particle_velocity", "Velocity of the largest particles at the slowest place.", "m/s", "u_p"),
            Output("contact_time", "Longest time of a particle in the tube.", "second", "t_k"),
        ),
        formulas=(
            "W_2 = W_1 + m_v/G",
            "Q_1 = G·v(t_1, W_1), Q_2 = G·v(t_2, W_2)",
            "d_max = 1000·{4·min(Q_1, Q_2)/[3600·π·(u_t + u_x)]}^0.5",
            "u_1 = min(Q_1, Q_2)/(3600·A_i), u_2 = max(Q_1, Q_2)/(3600·A_i), A_i = π/4·(d_i/1000)², d_i = d_max if none is given",
            "R_s = G_s/G, u_p = u_1 − u_t, t_k = L/u_p",
        ),
        assumptions=(
            ("The gas is slowest where its volume is smallest, nearly always at the cold end."),
            ("The volume of the solid is left out."),
        ),
        limitations=(
            (
                "The particles need a stretch to speed up, where most of the heat passes. The length has to come "
                "from a test or a stepwise calculation."
            ),
            ("Only surface water leaves in the few seconds; bound water needs a second dryer with more time."),
        ),
        sources=(
            BALANCE,
            ASHRAE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/D-4101",
            "mechanical/D-4401",
            "mechanical/S-1001",
        ),
        formula=_formula,
    )
)
