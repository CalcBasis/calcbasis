"""mechanical/U-6008 — Weisz-Prater criterion."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import bisect, positive, scope_error
from ._particles import DIFFUSION_CHAPTER, DIFFUSIVITY, PARTICLE_BALANCE, SURFACE_CONCENTRATION, effectiveness

CALC_ID = "mechanical/U-6008"


def _formula(v, ctx):
    number = v["observed_rate"] * v["particle_density"] * (v["radius"] / 1000.0) ** 2
    number /= v["diffusivity"] / 1e4 * v["surface_concentration"]
    if number > 1e5:
        raise scope_error(CALC_ID, "the number is above 100000: this does not happen in practice.", "Check the units.")

    def product(phi):
        return effectiveness("sphere", 1.0, phi)[0] * phi * phi

    phi = bisect(lambda x: product(x) - number, math.sqrt(number), number / 3.0 + 1.0 + math.sqrt(number))
    eta = number / phi**2
    if number > 1.0:
        ctx.warn("diffusion", "Diffusion in the pores slows the reaction clearly.")
    limit = bisect(lambda x: 0.95 - effectiveness("sphere", 1.0, x)[0], 0.1, 3.0)
    return {
        "number": number,
        "modulus": phi,
        "effectiveness": eta,
        "true_rate": v["observed_rate"] / eta,
        "radius_95": v["radius"] * limit / phi,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Weisz-Prater criterion for diffusion inside a catalyst particle",
        version="1.0.0",
        summary=(
            "Weisz-Prater number from a measured rate, which tells whether diffusion in the pores slows the "
            "reaction, with the Thiele modulus, the effectiveness factor and the true rate for a first order "
            "reaction in a sphere."
        ),
        keywords=(
            "Weisz-Prater criterion",
            "internal diffusion test",
            "observed rate catalyst",
            "pore diffusion check",
            "kinetic regime",
            "魏斯-普拉特判据",
            "内扩散判据",
            "内扩散是否消除",
            "实测反应速率",
            "动力学区",
        ),
        inputs=(
            positive("observed_rate", "Measured rate per mass of catalyst.", "mol/(kg*s)", "r_m"),
            positive("particle_density", "Density of the particle with its pores.", "kg/m**3", "ρ_p"),
            positive(
                "radius", "Radius of the particle; for other shapes three times volume over outer surface.", "mm", "R"
            ),
            DIFFUSIVITY,
            SURFACE_CONCENTRATION,
        ),
        outputs=(
            Output("number", "Weisz-Prater number.", "1", "N_WP"),
            Output("modulus", "Thiele modulus, first order.", "1", "φ"),
            Output("effectiveness", "Effectiveness factor, first order.", "1", "η"),
            Output("true_rate", "Rate per mass without diffusion in the pores.", "mol/(kg*s)", "r_t"),
            Output("radius_95", "Radius for an effectiveness factor of 0.95.", "mm", "R_95"),
        ),
        formulas=(
            "N_WP = r_m·ρ_p·R²/(D_e·C_s)",
            "N_WP = η·φ² = 3·(φ·coth φ − 1), solved for φ",
            "r_t = r_m/η, R_95 = R·φ_95/φ, η(φ_95) = 0.95",
        ),
        assumptions=(
            (
                "The particle has one temperature. Modulus, effectiveness factor and true rate hold for a first order "
                "reaction."
            ),
        ),
        limitations=(
            (
                "Far below 1 there is no diffusion resistance, far above 1 it rules. Between them look at the "
                "effectiveness factor."
            ),
            "The concentration must be that at the surface; check the outer film with U-6009.",
        ),
        sources=(
            DIFFUSION_CHAPTER,
            PARTICLE_BALANCE,
        ),
        related=(
            "mechanical/U-6009",
            "mechanical/U-6003",
            "mechanical/U-6001",
        ),
        formula=_formula,
    )
)
