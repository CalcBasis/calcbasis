"""mechanical/S-3002 — horizontal liquid-liquid separator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import DECANTER_LECTURE, MECHANICS, G, positive, share

CALC_ID = "mechanical/S-3002"


def _formula(v, ctx):
    mu, d = v["continuous_viscosity"] / 1000.0, v["droplet_diameter"] * 1e-6
    stokes = G * d**2 * abs(v["dispersed_density"] - v["continuous_density"]) / (18.0 * mu)
    used = min(stokes, v["velocity_cap"] / 1000.0)
    area = v["continuous_flow"] / 3600.0 / used
    level = v["interface_share"]
    width = 2.0 * math.sqrt(level * (1.0 - level))
    size = v["vessel_diameter"]
    if size is None:
        size = math.sqrt(area / (v["length_ratio"] * width))
    length = area / (width * size)
    segment = (math.acos(1.0 - 2.0 * level) - (1.0 - 2.0 * level) * width) / math.pi
    light_continuous = v["continuous_density"] < v["dispersed_density"]
    continuous_share = 1.0 - segment if light_continuous else segment
    shell = math.pi * size**2 / 4.0 * length
    if stokes > used:
        ctx.warn("velocity_capped", f"Stokes' law gives {1000.0 * stokes:.3g} mm/s; the lower cap is used.")
    band = v["band_share"] * size / used / 60.0
    if band < 2.0:
        ctx.warn("short_band_time", f"Droplets stay {band:.2g} min in the dispersion band; 2 to 5 min are usual.")
    return {
        "diameter": 1000.0 * size,
        "length": 1000.0 * length,
        "shape_ratio": length / size,
        "interface_area": area,
        "settling_velocity": stokes,
        "design_velocity": used,
        "band_time": band,
        "continuous_residence_time": 60.0 * continuous_share * shell / v["continuous_flow"],
        "dispersed_residence_time": 60.0 * (1.0 - continuous_share) * shell / v["dispersed_flow"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal liquid-liquid separator (decanter) size",
        version="1.0.0",
        summary=(
            "Diameter and length of a horizontal decanter in which the droplets of one liquid reach the interface "
            "before the other liquid leaves. With the time in the dispersion band and the residence time of both "
            "liquids."
        ),
        keywords=(
            "decanter design",
            "liquid-liquid separator",
            "oil water separator",
            "horizontal decanter",
            "interface area",
            "dispersion band",
            "倾析器",
            "液液分离器",
            "油水分离器",
            "卧式液液分离",
            "界面面积",
        ),
        inputs=(
            positive(
                "continuous_flow",
                "Flow of the continuous liquid, from which the droplets must settle.",
                "m**3/h",
                "Q_c",
            ),
            positive("dispersed_flow", "Flow of the liquid that arrives as droplets.", "m**3/h", "Q_d"),
            positive("continuous_density", "Density of the continuous liquid.", "kg/m**3", "ρ_c"),
            positive("dispersed_density", "Density of the droplets.", "kg/m**3", "ρ_d"),
            positive("continuous_viscosity", "Dynamic viscosity of the continuous liquid.", "mPa*s", "μ_c"),
            positive(
                "droplet_diameter",
                "Droplets that have to settle.",
                "um",
                "d",
                required=False,
                default=150.0,
                default_reason="usual design value for decanters",
            ),
            positive(
                "velocity_cap",
                "Highest settling velocity to count on.",
                "mm/s",
                "u_max",
                required=False,
                default=4.0,
                default_reason="usual cap that allows for eddies and uneven flow",
            ),
            positive(
                "length_ratio",
                "Length over diameter. Not used if the diameter is given.",
                "1",
                "λ",
                required=False,
                default=4.0,
                default_reason="common ratio for horizontal decanters",
            ),
            Param(
                "interface_share",
                "Height of the interface over the diameter.",
                symbol="x_h",
                required=False,
                default=0.5,
                default_reason="interface in the middle, where it is widest",
                hard_min=0.05,
                hard_max=0.95,
                range_reason="near the wall the interface is too narrow",
            ),
            share(
                "band_share",
                "Thickness of the dispersion band over the diameter.",
                "x_b",
                required=False,
                default=0.1,
                default_reason="usual assumption of 10 %",
            ),
            positive("vessel_diameter", "Inside diameter, if it is fixed.", "m", "D_g", required=False),
        ),
        checks=(
            Check(
                "density_difference",
                "hard",
                "The two liquids must have different densities",
                lambda v: v["dispersed_density"] != v["continuous_density"],
                hint="Liquids of equal density do not separate by gravity; check the two densities.",
            ),
        ),
        outputs=(
            Output("diameter", "Inside diameter.", "mm", "D"),
            Output("length", "Length between inlet and outlet.", "mm", "L"),
            Output("shape_ratio", "Length over diameter.", "1", "x_L"),
            Output("interface_area", "Area of the interface needed.", "m**2", "A_i"),
            Output("settling_velocity", "Velocity of the droplets by Stokes' law.", "m/s", "u_d"),
            Output("design_velocity", "Velocity used, at most the cap.", "m/s", "u"),
            Output("band_time", "Time of the droplets in the dispersion band.", "min", "t_b"),
            Output("continuous_residence_time", "Time the continuous liquid stays.", "min", "t_c"),
            Output("dispersed_residence_time", "Time the other liquid stays.", "min", "t_d"),
        ),
        formulas=(
            "u_d = g·d²·|ρ_d − ρ_c|/(18·μ_c), u = min(u_d, u_max)",
            "A_i = Q_c/u",
            "b/D = 2·√[x_h·(1 − x_h)]",
            "D = √[A_i/(λ·b/D)], or D = D_g; L = A_i/(b/D·D), x_L = L/D",
            "t_b = x_b·D/u",
            "t_c and t_d: share of the shell below or above the interface over the flow",
        ),
        assumptions=(
            ("The vessel is full of liquid; the lighter liquid is on top."),
            ("The continuous liquid spreads evenly over the interface."),
        ),
        limitations=(
            (
                "The droplet size is a design assumption. Pumps and valves make finer droplets, and coalescence "
                "can govern instead of settling: test with the real liquids."
            ),
            ("The outlet heights that hold the interface are in mechanical/S-3004."),
        ),
        sources=(
            DECANTER_LECTURE,
            MECHANICS,
        ),
        related=(
            "mechanical/S-3001",
            "mechanical/S-3004",
            "mechanical/S-1201",
        ),
        formula=_formula,
    )
)
