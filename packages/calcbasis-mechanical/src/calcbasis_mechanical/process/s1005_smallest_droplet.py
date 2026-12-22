"""mechanical/S-1005 — smallest droplet that a gas velocity lets fall."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import (
    DRAG_CORRELATION,
    FLAGAN,
    GAS_DENSITY,
    GAS_VISCOSITY,
    LIQUID_DENSITY,
    G,
    diameter_for_velocity,
    drag_coefficient,
    liquid_heavier,
    positive,
)

CALC_ID = "mechanical/S-1005"


def _formula(v, ctx):
    w, rho, mu = v["gas_velocity"], v["gas_density"], v["gas_viscosity"] / 1000.0
    liquid_heavier(CALC_ID, v["liquid_density"], rho)
    delta = v["liquid_density"] - rho
    d, re = diameter_for_velocity(w, delta, rho, mu, CALC_ID)
    if d > 1e-3:
        ctx.warn("large_droplets", "Even droplets of 1 mm are carried along: the gas is too fast for settling.")
    return {
        "droplet_diameter": d * 1e6,
        "reynolds": re,
        "drag_coefficient": drag_coefficient(re),
        "k_factor": w * (rho / delta) ** 0.5,
        "stokes_diameter": 1e6 * (18.0 * mu * w / (G * delta)) ** 0.5,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Smallest droplet that settles against a gas velocity",
        version="1.0.0",
        summary=(
            "Cut size of gravity separation: the droplet whose fall just matches the upward gas velocity. Larger "
            "droplets drop out, smaller ones leave with the gas. With the Souders-Brown K value that belongs to "
            "the velocity."
        ),
        keywords=(
            "droplet cut size",
            "smallest droplet separated",
            "droplet carryover",
            "entrained droplet size",
            "critical droplet diameter",
            "最小液滴直径",
            "可分离液滴",
            "液滴夹带",
            "分离粒径",
        ),
        inputs=(
            positive("gas_velocity", "Upward velocity of the gas, over the free cross-section.", "m/s", "v_g"),
            LIQUID_DENSITY,
            GAS_DENSITY,
            GAS_VISCOSITY,
        ),
        outputs=(
            Output("droplet_diameter", "Droplet that just hangs in the gas; larger ones fall.", "um", "d_c"),
            Output("k_factor", "Souders-Brown K value of this velocity.", "m/s", "K"),
            Output("reynolds", "Reynolds number of that droplet.", "1", "Re"),
            Output("drag_coefficient", "Drag coefficient of that droplet.", "1", "C_D"),
            Output("stokes_diameter", "Diameter that Stokes' law would give.", "um", "d_S"),
        ),
        formulas=(
            "C_D(Re)/Re = 4·g·μ_g·(ρ_l − ρ_g)/(3·ρ_g²·v_g³), solved for Re",
            "d_c = Re·μ_g/(ρ_g·v_g)",
            "C_D = 24/Re·(1 + 0.152·Re^0.677) + 0.417/(1 + 5070·Re^−0.94)",
            "K = v_g·√[ρ_g/(ρ_l − ρ_g)]",
            "d_S = √[18·μ_g·v_g/(g·(ρ_l − ρ_g))]",
        ),
        assumptions=(
            ("Vertical upward flow with the same velocity everywhere; round droplets that settle one by one."),
        ),
        limitations=(
            ("Uneven flow behind an inlet lets larger droplets escape."),
            ("In a horizontal vessel the gas crosses the path of the droplets; use mechanical/S-2101 there."),
        ),
        sources=(
            DRAG_CORRELATION,
            FLAGAN,
        ),
        related=(
            "mechanical/S-1001",
            "mechanical/S-1003",
            "mechanical/S-2001",
        ),
        formula=_formula,
    )
)
