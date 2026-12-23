"""mechanical/D-4201 — diameter of a rotary dryer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    PRESSURE,
    ROTARY_DRYER,
    air_pressure,
    one_of,
    positive,
    scope_error,
    share,
    volume,
)

CALC_ID = "mechanical/D-4201"

MASS_VELOCITY_RANGE = (300.0 * 4.882428, 5000.0 * 4.882428)  # 300 to 5000 lb/(h·ft²) in kg/(h·m²)


def _formula(v, ctx):
    dry, t, w = v["dry_gas_flow"], v["gas_temperature"], v["humidity_ratio"]
    pressure = air_pressure(CALC_ID, v, ctx)
    flow = dry * volume(t, w, pressure)  # m³/h
    mass = dry * (1.0 + w)
    limit = one_of(CALC_ID, v, ("largest_velocity", "largest_mass_velocity"))
    if limit == "largest_velocity":
        area = flow / 3600.0 / (v["velocity_share"] * v["largest_velocity"])
    else:
        area = mass / (v["velocity_share"] * v["largest_mass_velocity"])
    if v["free_share"] <= 0.0:
        raise scope_error(CALC_ID, "the gas needs a free cross section.", "The free share is close to 1.")
    diameter = math.sqrt(4.0 * area / v["free_share"] / math.pi)
    real = diameter if v["chosen_diameter"] is None else v["chosen_diameter"]
    section = math.pi / 4.0 * real**2
    velocity = flow / 3600.0 / section / v["free_share"]
    flux = mass / section
    over = (
        velocity > v["largest_velocity"]
        if limit == "largest_velocity"
        else (flux / v["free_share"] > v["largest_mass_velocity"])
    )
    if over:
        ctx.warn("too_fast", "In the chosen shell the gas is faster than allowed and carries fine material out.")
    if not MASS_VELOCITY_RANGE[0] <= flux <= MASS_VELOCITY_RANGE[1]:
        ctx.warn("mass_velocity", "Rotary dryers usually work with about 1460 to 24400 kg/(h·m²) of gas.")
    return {
        "diameter": diameter,
        "gas_volume_flow": flow,
        "gas_velocity": velocity,
        "mass_velocity": flux,
        "cross_section": section,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rotary dryer diameter from the gas flow",
        version="1.0.0",
        summary=(
            "Inside diameter of a rotary dryer in which the drying gas stays slow enough not to carry the material out."
        ),
        keywords=(
            "rotary drum dryer size",
            "rotary dryer cross section",
            "gas mass velocity dryer",
            "dust carry over",
            "转筒干燥器直径",
            "回转干燥机",
            "滚筒烘干机直径",
            "气体质量流速",
            "转筒烘干机选型",
        ),
        inputs=(
            positive("dry_gas_flow", "Flow of dry gas.", "kg/h", "G"),
            Param(
                "gas_temperature",
                "Temperature of the gas where its volume is largest, usually the hot end.",
                unit="degC",
                symbol="t_G",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "humidity_ratio",
                "Water in the gas there, kg per kg of dry gas.",
                unit="1",
                symbol="W",
                required=False,
                default=0.0,
                default_reason="dry gas",
                hard_min=0.0,
                hard_max=10.0,
            ),
            PRESSURE,
            ALTITUDE,
            positive(
                "largest_velocity",
                "Largest gas velocity without dust. Give this or the mass velocity.",
                "m/s",
                "u_m",
                required=False,
            ),
            positive(
                "largest_mass_velocity",
                "Largest mass velocity of the humid gas.",
                "kg/(m**2*hour)",
                "G_m",
                required=False,
            ),
            positive(
                "velocity_share",
                "Part of this limit that is used.",
                "1",
                "z_u",
                required=False,
                default=0.8,
                default_reason="margin of the example in the source",
                hard_max=1.0,
            ),
            share(
                "free_share",
                "Part of the cross section that the gas has for itself, beside the material.",
                "z_f",
                required=False,
                default=1.0,
                default_reason="velocity in the empty shell, as in the source",
            ),
            positive("chosen_diameter", "Inside diameter of a shell to check.", "m", "D_c", required=False),
        ),
        outputs=(
            Output("diameter", "Smallest inside diameter.", "m", "D"),
            Output("gas_volume_flow", "Volume flow of the gas.", "m**3/h", "Q_G"),
            Output("gas_velocity", "Gas velocity in the chosen shell, or in the smallest one.", "m/s", "u_G"),
            Output(
                "mass_velocity",
                "Mass velocity of the humid gas there, over the full cross section.",
                "kg/(m**2*hour)",
                "G_c",
            ),
            Output("cross_section", "Cross section of this shell.", "m**2", "A_c"),
        ),
        formulas=(
            "Q_G = G·v, with the volume v = 0.287042·(t_G + 273.15)·(1 + 1.607858·W)/p per kg of dry gas",
            "A = Q_G/(3600·z_u·u_m) or A = G·(1 + W)/(z_u·G_m)",
            "D = [4·A/(π·z_f)]^½, D_1 = D_c or D",
            "A_c = (π/4)·D_1², u_G = Q_G/(3600·A_c·z_f), G_c = G·(1 + W)/A_c",
        ),
        assumptions=(
            ("The gas has the properties of humid air."),
            ("The gas spreads evenly over the cross section."),
        ),
        limitations=(
            (
                "The velocity that carries dust depends on the size of the fines; take it from a test or from "
                "mechanical/S-1001 for the particles."
            ),
            ("Flights that shower the material let fines go at a lower velocity."),
        ),
        sources=(ROTARY_DRYER,),
        related=(
            "mechanical/D-4202",
            "mechanical/D-4203",
            "mechanical/D-4206",
            "mechanical/D-4101",
        ),
        formula=_formula,
    )
)
