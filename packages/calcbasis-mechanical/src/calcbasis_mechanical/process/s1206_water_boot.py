"""mechanical/S-1206 — water boot of a horizontal separator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, register

from ._common import MECHANICS, NPTEL_DROPS, droplet_velocity, positive, share, upright_diameter

CALC_ID = "mechanical/S-1206"


def _formula(v, ctx):
    mu, d = v["water_viscosity"] / 1000.0, v["droplet_diameter"] * 1e-6
    rise = droplet_velocity(d, v["water_density"] - v["oil_density"], mu)
    allowed, flow = v["velocity_share"] * rise, v["water_flow"] / 3600.0
    least = upright_diameter(flow, allowed)
    size = least if v["boot_diameter"] is None else v["boot_diameter"] / 1000.0
    velocity = 4.0 * flow / (math.pi * size**2)
    re = v["water_density"] * rise * d / mu
    if velocity > allowed * (1.0 + 1e-9):
        ctx.warn("oil_carried_down", "The water sinks faster than the oil droplets may rise; oil leaves with it.")
    if v["drum_diameter"] is not None and size >= v["drum_diameter"] / 1000.0:
        ctx.warn("wider_than_drum", "The boot is as wide as the drum; use a separator with a weir instead.")
    if re > 1.0:
        ctx.warn("beyond_stokes", f"The Reynolds number is {re:.3g}: above 1 the droplets are slower than shown.")
    return {
        "minimum_diameter": least * 1000.0,
        "rise_velocity": rise * 1000.0,
        "water_velocity": velocity * 1000.0,
        "water_volume": flow * v["residence_time"] * 60000.0,
        "water_height": velocity * v["residence_time"] * 60000.0,
        "smallest_droplet": v["droplet_diameter"] * math.sqrt(velocity / rise),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Water boot of a horizontal separator",
        version="1.0.0",
        summary=(
            "Diameter and height of the boot below a horizontal drum that collects a little water from oil or "
            "condensate. The water sinks more slowly than oil droplets rise."
        ),
        keywords=(
            "water boot",
            "separator boot sizing",
            "sump horizontal drum",
            "reflux drum boot",
            "drop-out boot",
            "集液包",
            "分水包",
            "水包尺寸",
            "回流罐水包",
            "卧式罐集水包",
        ),
        inputs=(
            positive("water_flow", "Water that collects in the drum.", "m**3/h", "Q_w"),
            positive("water_density", "Density of the water.", "kg/m**3", "ρ_w"),
            positive("oil_density", "Density of the oil.", "kg/m**3", "ρ_o"),
            positive("water_viscosity", "Dynamic viscosity of the water.", "mPa*s", "μ_w"),
            positive("droplet_diameter", "Smallest oil droplet that must rise out of the water.", "um", "d"),
            positive(
                "residence_time", "Time for which the boot holds the water between empty and normal level.", "min", "t"
            ),
            share(
                "velocity_share",
                "Water velocity as a share of the rise velocity.",
                "x_v",
                required=False,
                default=1.0,
                default_reason="no margin",
            ),
            positive("boot_diameter", "Inside diameter of the boot, if it is known.", "mm", "D_b", required=False),
            positive("drum_diameter", "Inside diameter of the drum above, for a check.", "mm", "D", required=False),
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
            Output("minimum_diameter", "Least inside diameter of the boot.", "mm", "D_min"),
            Output("rise_velocity", "Rise velocity of the oil droplets.", "mm/s", "w"),
            Output("water_velocity", "Velocity of the water in the boot.", "mm/s", "v_w"),
            Output("water_volume", "Water held in the boot.", "L", "V_w"),
            Output("water_height", "Height of that water, without the bottom head.", "mm", "h_w"),
            Output("smallest_droplet", "Smallest droplet that still rises.", "um", "d_s"),
        ),
        formulas=(
            "w = g·d²·(ρ_w − ρ_o)/(18·μ_w)",
            "D_min = √[4·Q_w/(π·x_v·w)]",
            "v_w = 4·Q_w/(π·D_b²), D_b = D_min if not given",
            "V_w = Q_w·t, h_w = v_w·t",
            "d_s = d·√(v_w/w)",
        ),
        assumptions=(("The oil droplets follow Stokes' law, and the water sinks evenly over the whole section."),),
        limitations=(
            ("Add the bottom head and the distance from the highest level to the drum to the height."),
            ("Large openings weaken the drum: check the reinforcement, for example with mechanical/V-4002."),
            ("The droplet size is a choice; half the size needs twice the diameter."),
        ),
        sources=(
            NPTEL_DROPS,
            MECHANICS,
        ),
        related=(
            "mechanical/S-3001",
            "mechanical/S-3106",
            "mechanical/S-3002",
        ),
        formula=_formula,
    )
)
