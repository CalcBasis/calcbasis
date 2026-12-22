"""mechanical/S-3003 — upright liquid-liquid separator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, register

from ._common import DECANTER_LECTURE, MECHANICS, NPTEL_DROPS, droplet_velocity, positive, share, upright_diameter

CALC_ID = "mechanical/S-3003"


def _formula(v, ctx):
    d, delta = v["droplet_diameter"] * 1e-6, v["heavy_density"] - v["light_density"]
    rise = droplet_velocity(d, delta, v["heavy_viscosity"] / 1000.0)
    fall = droplet_velocity(d, delta, v["light_viscosity"] / 1000.0)
    heavy, light = v["heavy_flow"] / 3600.0, v["light_flow"] / 3600.0
    for_heavy = upright_diameter(heavy, v["velocity_share"] * rise)
    for_light = upright_diameter(light, v["velocity_share"] * fall)
    least = max(for_heavy, for_light)
    size = least if v["vessel_diameter"] is None else v["vessel_diameter"] / 1000.0
    area = math.pi * size**2 / 4.0
    down, up = heavy / area, light / area
    if size < least * (1.0 - 1e-9):
        ctx.warn("too_narrow", "The liquids flow faster than the droplets settle; one leaves with the other.")
    re = max(v["heavy_density"] * rise * d / v["heavy_viscosity"], v["light_density"] * fall * d / v["light_viscosity"])
    if re * 1000.0 > 1.0:
        ctx.warn("beyond_stokes", "The droplet Reynolds number is above 1; the droplets are slower than shown.")
    out = {
        "minimum_diameter": least * 1000.0,
        "diameter_heavy": for_heavy * 1000.0,
        "diameter_light": for_light * 1000.0,
        "rise_velocity": rise * 1000.0,
        "fall_velocity": fall * 1000.0,
        "heavy_velocity": down * 1000.0,
        "light_velocity": up * 1000.0,
    }
    if v["heavy_height"] is not None:
        out["heavy_time"] = v["heavy_height"] / 1000.0 / down / 60.0
    if v["light_height"] is not None:
        out["light_time"] = v["light_height"] / 1000.0 / up / 60.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Upright liquid-liquid separator size",
        version="1.0.0",
        summary=(
            "Diameter of an upright vessel that parts two liquids which enter between the layers. Light droplets "
            "must rise against the heavy liquid that flows down, and heavy droplets must fall against the light "
            "liquid that flows up."
        ),
        keywords=(
            "vertical decanter",
            "upright liquid-liquid separator",
            "vertical oil water separator vessel",
            "two-phase liquid settler upright",
            "coalescer vessel diameter",
            "立式液液分离器",
            "立式倾析器",
            "立式油水分离罐",
            "液液分层罐直径",
        ),
        inputs=(
            positive("heavy_flow", "Flow of the heavy liquid, which leaves at the bottom.", "m**3/h", "Q_h"),
            positive("light_flow", "Flow of the light liquid, which leaves at the top.", "m**3/h", "Q_l"),
            positive("heavy_density", "Density of the heavy liquid.", "kg/m**3", "ρ_h"),
            positive("light_density", "Density of the light liquid.", "kg/m**3", "ρ_l"),
            positive("heavy_viscosity", "Dynamic viscosity of the heavy liquid.", "mPa*s", "μ_h"),
            positive("light_viscosity", "Dynamic viscosity of the light liquid.", "mPa*s", "μ_l"),
            positive("droplet_diameter", "Smallest droplet that must be parted.", "um", "d"),
            share(
                "velocity_share",
                "Velocity of the liquids as a share of the settling velocity.",
                "x_v",
                required=False,
                default=1.0,
                default_reason="no margin",
            ),
            positive("vessel_diameter", "Inside diameter, if it is known.", "mm", "D", required=False),
            positive("heavy_height", "Height of the heavy layer, for its residence time.", "mm", "h_h", required=False),
            positive("light_height", "Height of the light layer, for its residence time.", "mm", "h_l", required=False),
        ),
        checks=(
            Check(
                "densities_ordered",
                "hard",
                "The heavy liquid must be denser than the light one",
                lambda v: v["heavy_density"] > v["light_density"],
                hint="Check whether the two densities were swapped.",
            ),
        ),
        outputs=(
            Output("minimum_diameter", "Least inside diameter.", "mm", "D_min"),
            Output("diameter_heavy", "Diameter that the heavy liquid needs.", "mm", "D_h"),
            Output("diameter_light", "Diameter that the light liquid needs.", "mm", "D_l"),
            Output("rise_velocity", "Rise velocity of light droplets in the heavy liquid.", "mm/s", "w_r"),
            Output("fall_velocity", "Settling velocity of heavy droplets in the light liquid.", "mm/s", "w_f"),
            Output("heavy_velocity", "Velocity of the heavy liquid downwards.", "mm/s", "v_h"),
            Output("light_velocity", "Velocity of the light liquid upwards.", "mm/s", "v_l"),
            Output("heavy_time", "Residence time of the heavy liquid.", "min", "t_h"),
            Output("light_time", "Residence time of the light liquid.", "min", "t_l"),
        ),
        formulas=(
            "w_r = g·d²·(ρ_h − ρ_l)/(18·μ_h), w_f = g·d²·(ρ_h − ρ_l)/(18·μ_l)",
            "D_h = √[4·Q_h/(π·x_v·w_r)], D_l = √[4·Q_l/(π·x_v·w_f)]",
            "D_min = max(D_h, D_l)",
            "v_h = 4·Q_h/(π·D²), v_l = 4·Q_l/(π·D²), D = D_min if not given",
            "t_h = h_h/v_h, t_l = h_l/v_l",
        ),
        assumptions=(
            ("The feed enters calmly at the interface, and each liquid flows evenly over the section."),
            ("The droplets follow Stokes' law."),
        ),
        limitations=(
            ("For the same flow a horizontal vessel has a larger interface; compare with mechanical/S-3002."),
            ("Emulsions do not follow these rules. A bottle test shows whether and how fast the liquids part."),
            ("The height of the overflow leg follows from mechanical/S-3004."),
        ),
        sources=(
            DECANTER_LECTURE,
            NPTEL_DROPS,
            MECHANICS,
        ),
        related=(
            "mechanical/S-3001",
            "mechanical/S-3002",
            "mechanical/S-3004",
        ),
        formula=_formula,
    )
)
