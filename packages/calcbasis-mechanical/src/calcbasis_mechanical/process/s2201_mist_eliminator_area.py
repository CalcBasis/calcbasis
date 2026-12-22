"""mechanical/S-2201 — face area of a mesh or vane mist eliminator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GAS_DENSITY, GAS_FLOW, LIQUID_DENSITY, MECHANICS, MIST_ELIMINATORS, liquid_heavier, positive, share

CALC_ID = "mechanical/S-2201"

FOOT = 0.3048
# design K in ft/s for (vertical, horizontal) gas flow
K_VALUES = {"mesh": (0.35, 0.42), "vane": (0.50, 0.65), "double_pocket_vane": (1.0, 1.0)}


def _formula(v, ctx):
    rho, rho_l = v["gas_density"], v["liquid_density"]
    liquid_heavier(CALC_ID, rho_l, rho)
    k = v["k_factor"]
    if k is None:
        k = K_VALUES[v["element"]][v["flow_direction"] == "horizontal"] * FOOT
    k *= v["derating"]
    allowed, flow = k * math.sqrt((rho_l - rho) / rho), v["gas_flow"] / 3600.0
    area = flow / allowed
    out = {
        "needed_area": area,
        "needed_diameter": math.sqrt(4.0 * area / math.pi) * 1000.0,
        "k_used": k,
        "design_velocity": allowed,
    }
    if v["face_area"] is not None:
        velocity = flow / v["face_area"]
        load = velocity / allowed
        out |= {
            "velocity": velocity,
            "load_share": load,
            "minimum_flow": 0.3 * allowed * v["face_area"] * 3600.0,
            "maximum_flow": 1.1 * allowed * v["face_area"] * 3600.0,
        }
        if load > 1.1:
            ctx.warn("flooded", "Above 110 % of the design velocity the element floods and droplets are torn off.")
        elif load < 0.3:
            ctx.warn("too_slow", "Below 30 % of the design velocity small droplets drift around the wires or vanes.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mist eliminator area: wire mesh or vane pack",
        version="1.0.0",
        summary=(
            "Face area of a wire mesh pad or a vane pack from the K value for the type and the direction of the "
            "gas. For an existing element, the load and the range of gas flow in which it works."
        ),
        keywords=(
            "mist eliminator area",
            "demister pad size",
            "wire mesh pad K factor",
            "vane pack mist eliminator",
            "chevron mist eliminator",
            "demister K value",
            "除沫器面积",
            "丝网除沫器面积",
            "丝网除沫器直径",
            "叶片式除沫器",
            "折流板除雾器",
            "除沫器选型",
        ),
        inputs=(
            GAS_FLOW,
            GAS_DENSITY,
            LIQUID_DENSITY,
            Param(
                "element",
                "Wire mesh pad, single vane pack or vane pack with double pockets.",
                kind="choice",
                choices=("mesh", "vane", "double_pocket_vane"),
                required=False,
                default="mesh",
                default_reason="the most common type",
            ),
            Param(
                "flow_direction",
                "Direction of the gas through the element.",
                kind="choice",
                choices=("vertical", "horizontal"),
                required=False,
                default="vertical",
                default_reason="a pad across an upright vessel",
            ),
            positive("k_factor", "K value of the supplier, instead of the usual one.", "m/s", "K_g", required=False),
            share(
                "derating",
                "Reduction of K for high pressure, vacuum or liquids that wet badly.",
                "x_K",
                required=False,
                default=1.0,
                default_reason="1 to 7 bar and clean liquid",
            ),
            positive("face_area", "Area of an existing element.", "m**2", "A", required=False),
        ),
        outputs=(
            Output("needed_area", "Face area needed.", "m**2", "A_n"),
            Output("needed_diameter", "Diameter of a round element with this area.", "mm", "D_n"),
            Output("k_used", "K value after the reduction.", "m/s", "K"),
            Output("design_velocity", "Design velocity of the gas.", "m/s", "v_d"),
            Output("velocity", "Velocity in the existing element.", "m/s", "v"),
            Output("load_share", "Velocity over design velocity.", "1", "x_v"),
            Output("minimum_flow", "Lowest gas flow at which it works well.", "m**3/h", "Q_1"),
            Output("maximum_flow", "Highest gas flow.", "m**3/h", "Q_2"),
        ),
        formulas=(
            "K_g: mesh 0.35 ft/s upwards and 0.42 ft/s sideways, vanes 0.50 and 0.65 ft/s, double-pocket vanes 1.0 ft/s",
            "K = x_K·K_g, v_d = K·√[(ρ_l − ρ_g)/ρ_g]",
            "A_n = Q_g/v_d, D_n = √(4·A_n/π)",
            "v = Q_g/A, x_v = v/v_d",
            "Q_1 = 0.3·v_d·A, Q_2 = 1.1·v_d·A",
        ),
        assumptions=(("The gas meets the whole face evenly. Support rings and beams are not part of the area."),),
        limitations=(
            (
                "The values are for little liquid, below about 0.1 per cent of the volume. More liquid needs a "
                "separator before the element."
            ),
            (
                "The source allows for up to 40 per cent less at vacuum and above about 7 bar: enter 0.6 to 1 as "
                "the reduction."
            ),
            ("The droplets caught depend on the wires or vanes; see mechanical/S-2202 for a mesh pad."),
        ),
        sources=(
            MIST_ELIMINATORS,
            MECHANICS,
        ),
        related=(
            "mechanical/S-1003",
            "mechanical/S-2202",
            "mechanical/S-2001",
        ),
        formula=_formula,
    )
)
