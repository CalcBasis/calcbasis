"""mechanical/S-3007 — gravity oil-water separator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import MECHANICS, OIL_SEPARATOR, droplet_velocity, positive

CALC_ID = "mechanical/S-3007"

FOOT = 0.3048
# velocity ratio and design factor, figure 4 of the source
FACTORS = ((3.0, 1.28), (6.0, 1.37), (10.0, 1.52), (15.0, 1.64), (20.0, 1.74))


def _factor(ratio):
    if ratio <= FACTORS[0][0]:
        return FACTORS[0][1]
    for (x0, y0), (x1, y1) in zip(FACTORS, FACTORS[1:], strict=False):
        if ratio <= x1:
            return y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    return FACTORS[-1][1]


def _formula(v, ctx):
    flow, width = v["water_flow"] / 3600.0, v["channel_width"] / 1000.0
    mu, delta = v["water_viscosity"] / 1000.0, v["water_density"] - v["oil_density"]
    rise = droplet_velocity(v["droplet_diameter"] * 1e-6, delta, mu)
    speed = min(15.0 * rise, 3.0 * FOOT / 60.0)
    section = flow / speed
    count = v["channels"] or max(2, math.ceil(section / (160.0 * FOOT**2) * (1.0 - 1e-9)))
    depth = section / (count * width)
    ratio = speed / rise
    factor = _factor(ratio)
    settling = factor * ratio * depth
    length = max(settling, 5.0 * width)
    if not 6.0 <= width / FOOT * (1.0 + 1e-9) or width / FOOT > 20.0 * (1.0 + 1e-9):
        ctx.warn("width_range", "Channels are usually 1.8 to 6.1 m (6 to 20 ft) wide.")
    if not 3.0 * FOOT <= depth * (1.0 + 1e-9) or depth > 8.0 * FOOT * (1.0 + 1e-9):
        ctx.warn("depth_range", "The water is usually 0.9 to 2.4 m (3 to 8 ft) deep. Change the width or the channels.")
    if not 0.3 <= depth / width * (1.0 + 1e-9) or depth / width > 0.5 * (1.0 + 1e-9):
        ctx.warn("depth_ratio_range", "The depth should be 0.3 to 0.5 of the width. Change the width or the channels.")
    return {
        "length": length,
        "settling_length": settling,
        "water_depth": depth,
        "channels": count,
        "rise_velocity": rise * 1000.0,
        "flow_velocity": speed * 1000.0,
        "velocity_ratio": ratio,
        "design_factor": factor,
        "flow_section": section,
        "depth_ratio": depth / width,
        "surface_area": count * width * length,
        "residence_time": count * width * depth * length / flow / 60.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gravity oil-water separator (API type basin)",
        version="1.0.0",
        summary=(
            "Number, depth and length of the channels of a gravity separator for oily waste water, for oil "
            "droplets of 150 µm. With the factor for turbulence and short-circuiting and the usual limits of the "
            "proportions."
        ),
        keywords=(
            "API oil-water separator",
            "gravity oil separator",
            "oil interceptor basin",
            "oily waste water separator",
            "oil trap basin",
            "refinery separator",
            "隔油池",
            "平流隔油池",
            "API隔油池",
            "含油污水隔油",
            "重力油水分离池",
        ),
        inputs=(
            positive("water_flow", "Largest flow of oily water.", "m**3/h", "Q"),
            positive("water_density", "Density of the water.", "kg/m**3", "ρ_w"),
            positive("oil_density", "Density of the oil.", "kg/m**3", "ρ_o"),
            positive("water_viscosity", "Dynamic viscosity of the water at its lowest temperature.", "mPa*s", "μ_w"),
            positive("channel_width", "Width of one channel.", "mm", "B"),
            Param(
                "channels",
                "Number of channels side by side. Left out, the least number that the source allows.",
                unit="1",
                symbol="n",
                whole=True,
                required=False,
                hard_min=1,
                hard_max=100,
            ),
            positive(
                "droplet_diameter",
                "Oil droplet that the basin must catch.",
                "um",
                "d",
                required=False,
                default=150.0,
                default_reason="the usual size for gravity separators",
            ),
        ),
        checks=(
            Check(
                "oil_floats",
                "hard",
                "The oil must be lighter than the water",
                lambda v: v["oil_density"] < v["water_density"],
                hint="Check whether the two densities were swapped.",
            ),
        ),
        outputs=(
            Output("length", "Length of a channel, at least 5 widths.", "m", "L"),
            Output("settling_length", "Length that the droplets need.", "m", "L_s"),
            Output("water_depth", "Depth of the water, without freeboard.", "m", "H"),
            Output("channels", "Number of channels.", "1", "n_c"),
            Output("rise_velocity", "Rise velocity of the oil droplet.", "mm/s", "w"),
            Output("flow_velocity", "Velocity of the water.", "mm/s", "v_w"),
            Output("velocity_ratio", "Velocity of the water over the rise velocity.", "1", "x_w"),
            Output("design_factor", "Factor for turbulence and short-circuiting.", "1", "F"),
            Output("flow_section", "Cross-section of all channels.", "m**2", "A_c"),
            Output("depth_ratio", "Depth over width.", "1", "x_H"),
            Output("surface_area", "Area of the water surface.", "m**2", "A_s"),
            Output("residence_time", "Time in the basin.", "min", "t"),
        ),
        formulas=(
            "w = g·d²·(ρ_w − ρ_o)/(18·μ_w)",
            "v_w = min(15·w, 3 ft/min), x_w = v_w/w",
            "A_c = Q/v_w; n_c = A_c/(160 ft²), rounded up and at least 2",
            "H = A_c/(n_c·B), x_H = H/B",
            "F = 1.28, 1.37, 1.52, 1.64, 1.74 for x_w = 3, 6, 10, 15, 20, straight lines between",
            "L_s = F·x_w·H, L = max(L_s, 5·B)",
            "A_s = n_c·B·L, t = A_s·H/Q",
        ),
        assumptions=(
            ("Free oil only, with droplets that follow Stokes' law."),
            ("The water spreads evenly over the channels."),
        ),
        limitations=(
            (
                "Droplets below the chosen size, emulsified oil and dissolved oil pass. Fine droplets need "
                "plates, see mechanical/S-3006, or flotation."
            ),
            (
                "The design rules are read from a survey that restates those of the American Petroleum Institute; "
                "API 421 itself was not read."
            ),
            ("Freeboard, inlet section, sludge space and oil skimmer come on top."),
        ),
        sources=(
            OIL_SEPARATOR,
            MECHANICS,
        ),
        related=(
            "mechanical/S-3006",
            "mechanical/S-3001",
            "mechanical/S-6101",
        ),
        formula=_formula,
    )
)
