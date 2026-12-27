"""mechanical/U-7002 — flow regime of a bubble column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._bubbles import BUBBLE_REVIEW, GAS_VELOCITY, GRAVITY, LIQUID, WIDTH, Liquid
from ._common import exp_or_zero, own, positive, scope_error

CALC_ID = "mechanical/U-7002"


def _formula(v, ctx):
    u, d, fluid, gas = v["gas_velocity"], v["column_diameter"], Liquid(v), v["gas_density"]
    if gas >= fluid.density:
        raise scope_error(CALC_ID, "the gas is denser than the liquid.", "Check the densities.")
    scale = math.sqrt(fluid.tension / (GRAVITY * (fluid.density - gas)))
    wide = (v["hydraulic_diameter"] or d) / scale
    opening = v["opening"] / 1000.0
    if v["sparger_bubble"] is None:
        bubble = (6.0 * fluid.tension * opening / (GRAVITY * (fluid.density - gas))) ** (1.0 / 3.0)
    else:
        bubble = v["sparger_bubble"] / 1000.0
    hole = bubble / opening
    aspect = v["clear_height"] / d
    swarm = (
        1.125
        * fluid.tension
        / fluid.viscosity
        * fluid.morton() ** 0.273
        * (fluid.density / gas) ** 0.03
        * wide**0.4
        * aspect**-0.3
        * hole**-0.39
    )
    ratio = (
        1.55
        * exp_or_zero(-193.0 * gas**-0.61 * fluid.viscosity**0.5 * fluid.tension**0.11)
        * wide**0.5
        * aspect**-0.31
        * hole**0.01
    )
    if ratio >= 0.6 or ratio < 1e-6:
        raise scope_error(
            CALC_ID,
            f"the correlation gives a holdup of {ratio:.3g} at the transition, which is not possible.",
            "It does not hold for these data.",
        )
    out = {
        "transition_velocity": ratio * swarm,
        "swarm_velocity": swarm,
        "velocity_ratio": u / (ratio * swarm),
        "holdup_transition": ratio,
        "diameter_number": wide,
        "aspect_ratio": aspect,
        "bubble_diameter": 1000.0 * bubble,
        "opening_number": hole,
    }
    if u <= ratio * swarm:
        out["holdup"] = u / swarm
    else:
        ctx.warn("churning", "The gas is faster than at the transition: large bubbles and churning flow.")
    if wide < 52.0:
        ctx.warn("narrow_column", "The column is narrow: slugs can form at a high gas velocity.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flow regime of a bubble column: transition velocity",
        version="1.0.1",
        summary=(
            "Gas velocity at which even bubbling in a bubble column turns into churning flow with large bubbles, "
            "by the correlation of Besagni and Inzoli, and the holdup below it."
        ),
        keywords=(
            "bubble column flow regime",
            "transition velocity",
            "homogeneous heterogeneous regime",
            "bubble swarm velocity",
            "churn turbulent",
            "鼓泡塔流型",
            "均匀鼓泡",
            "流型转变速度",
            "湍动鼓泡",
            "气泡群速度",
        ),
        inputs=(
            GAS_VELOCITY,
            WIDTH,
            positive(
                "hydraulic_diameter",
                "Hydraulic diameter, if there are tubes in the column.",
                "m",
                "d_h",
                required=False,
                default_reason="that of the empty column",
            ),
            positive("clear_height", "Height of the liquid without gas.", "m", "H_0"),
            positive("opening", "Hole diameter of the sparger.", "mm", "d_o"),
            positive(
                "sparger_bubble",
                "Diameter of the bubbles that leave the sparger, if it is known.",
                "mm",
                "d_b",
                required=False,
                default_reason="from the balance of buoyancy and surface tension at a hole, for a low gas flow",
            ),
            *LIQUID,
            positive(
                "gas_density",
                "Density of the gas at the conditions in the column.",
                "kg/m**3",
                "ρ_G",
                required=False,
                default=1.2,
                default_reason="air at room conditions",
            ),
        ),
        outputs=(
            Output("transition_velocity", "Superficial gas velocity at the transition.", "m/s", "u_t"),
            Output("swarm_velocity", "Rise velocity of the bubbles in the even regime.", "m/s", "u_s"),
            Output("velocity_ratio", "Gas velocity over transition velocity: below 1 even bubbling.", "1", "f_u"),
            Output("holdup", "Gas holdup in the even regime, below the transition.", "1", "ε_G"),
            Output("holdup_transition", "Gas holdup at the transition.", "1", "ε_t"),
            Output("diameter_number", "Hydraulic diameter without dimension: above 52 the column is wide.", "1", "D_h"),
            Output("aspect_ratio", "Height of the liquid over the diameter.", "1", "f_A"),
            Output("bubble_diameter", "Diameter of the bubbles that leave the sparger.", "mm", "d_b"),
            Output("opening_number", "That diameter over the hole of the sparger.", "1", "D_o"),
        ),
        formulas=(
            "u_s = 1.125·(σ_L/μ_L)·[σ_L³·ρ_L/(g·μ_L⁴)]^(−0.273)·(ρ_L/ρ_G)^0.03·D_h^0.4·f_A^(−0.3)·D_o^(−0.39)",
            "u_t = 1.55·u_s·exp(−193·ρ_G^(−0.61)·μ_L^0.5·σ_L^0.11)·D_h^0.5·f_A^(−0.31)·D_o^0.01, in SI units",
            "D_h = d_h/l, l = √[σ_L/(g·(ρ_L − ρ_G))], f_A = H_0/d_c",
            "D_o = d_b/d_o, d_b = [6·σ_L·d_o/(g·(ρ_L − ρ_G))]^(1/3) if it is not given",
            "ε_G = u_G/u_s for u_G ≤ u_t, ε_t = u_t/u_s",
        ),
        assumptions=("Liquid at rest, no solids, bubbles spread evenly by the sparger.",),
        limitations=(
            (
                "The review gives 0.02 to 0.04 m/s for the transition of water and air in wide columns with a coarse "
                "sparger; the correlation is an estimate of that order."
            ),
            "Fine spargers put the transition off, viscous liquids and wide holes bring it on.",
            "Outside of water-like liquids the exponential falls steeply with the viscosity: test such liquids.",
            "The review takes the size of the bubbles at the sparger from another paper that was not read. Here it is that of slow bubbling from one hole; a high gas flow per hole gives larger bubbles, so give their size if it is known.",
        ),
        sources=(
            BUBBLE_REVIEW,
            own(
                "Bubble that leaves a hole at a low gas flow",
                "Buoyancy π·d_b³·g·(ρ_L − ρ_G)/6 against the surface tension π·d_o·σ_L around the hole.",
            ),
        ),
        related=(
            "mechanical/U-7001",
            "mechanical/U-7003",
            "mechanical/S-7009",
        ),
        formula=_formula,
    )
)
