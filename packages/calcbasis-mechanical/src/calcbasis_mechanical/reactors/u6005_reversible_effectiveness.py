"""mechanical/U-6005 — effectiveness factor of a reversible reaction."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import nonnegative, own, positive
from ._particles import DIFFUSION_CHAPTER, DIFFUSIVITY, effectiveness

CALC_ID = "mechanical/U-6005"


def _formula(v, ctx):
    k, big = v["rate_constant"], v["equilibrium_constant"]
    inner = v["diffusivity"]
    outer = v["product_diffusivity"] or inner
    square = k * (v["size"] / 10.0) ** 2 / inner
    phi_1, phi = math.sqrt(square), math.sqrt(square * (1.0 + inner / (big * outer)))
    eta = effectiveness(v["shape"], 1.0, phi)[0]
    a, b = v["surface_concentration"], v["surface_product"]
    rate = eta * k * (a - b / big)
    if rate < 0.0:
        ctx.warn("runs_backwards", "The surface lies beyond the equilibrium: the reaction runs backwards.")
    return {
        "effectiveness": eta,
        "modulus": phi,
        "modulus_forward": phi_1,
        "effectiveness_forward": effectiveness(v["shape"], 1.0, phi_1)[0],
        "rate": rate,
        "equilibrium_concentration": (inner * a + outer * b) / (inner + big * outer),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effectiveness factor of a reversible first order reaction",
        version="1.0.0",
        summary=(
            "Thiele modulus and effectiveness factor of a catalyst particle for a first order reaction that also "
            "runs backwards, with different diffusivities of reactant and product, and the net rate."
        ),
        keywords=(
            "reversible reaction effectiveness factor",
            "Thiele modulus reversible",
            "internal diffusion equilibrium reaction",
            "net rate catalyst particle",
            "可逆反应有效因子",
            "可逆反应蒂勒模数",
            "内扩散",
            "净速率",
            "催化剂颗粒",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the particle.",
                kind="choice",
                choices=("slab", "cylinder", "sphere"),
                default="sphere",
                default_reason="usual form",
            ),
            positive("size", "Radius of the sphere or long cylinder, or half thickness of the slab.", "mm", "R"),
            positive("rate_constant", "Rate constant of the forward reaction per volume of particle.", "1/s", "k_v"),
            positive("equilibrium_constant", "Equilibrium constant C_B/C_A.", "1", "K"),
            DIFFUSIVITY,
            positive("product_diffusivity", "Effective diffusivity of the product.", "cm**2/s", "D_p", required=False),
            positive("surface_concentration", "Concentration of A at the outer surface.", "mol/m**3", "C_s"),
            nonnegative(
                "surface_product",
                "Concentration of the product there.",
                "mol/m**3",
                "C_p",
                required=False,
                default=0.0,
                default_reason="no product in the gas",
            ),
        ),
        outputs=(
            Output("effectiveness", "Net rate over the net rate without diffusion resistance.", "1", "η"),
            Output("modulus", "Thiele modulus of the reversible reaction.", "1", "φ"),
            Output("modulus_forward", "Thiele modulus of the forward reaction alone.", "1", "φ_1"),
            Output("effectiveness_forward", "Effectiveness factor if the reaction did not run backwards.", "1", "η_1"),
            Output(
                "rate",
                "Net rate per volume of particle; negative if the reaction runs backwards.",
                "mol/(m**3*s)",
                "r_v",
            ),
            Output(
                "equilibrium_concentration", "Concentration of A at equilibrium inside the particle.", "mol/m**3", "C_e"
            ),
        ),
        formulas=(
            "φ² = k_v·R²·[1/D_e + 1/(K·D_p)], φ_1² = k_v·R²/D_e",
            "η = 3·(φ·coth φ − 1)/φ² (sphere), 2·I_1(φ)/(φ·I_0(φ)) (cylinder), tanh φ/φ (slab)",
            "r_v = η·k_v·(C_s − C_p/K)",
            "C_e = (D_e·C_s + D_p·C_p)/(D_e + K·D_p)",
        ),
        assumptions=(
            "A = B, first order both ways, one temperature in the particle, constant diffusivities.",
            "No resistance of the film outside.",
        ),
        limitations=(
            (
                "With a small equilibrium constant the product must get out as fast as the reactant comes in, so the "
                "factor is much lower than that of the forward reaction."
            ),
            "For other orders use the effectiveness factor near equilibrium with a linearised rate.",
        ),
        sources=(
            DIFFUSION_CHAPTER,
            own(
                "Reversible reaction in a particle",
                "The difference from equilibrium obeys the same equation as an irreversible first order reaction with the two diffusivities joined.",
            ),
        ),
        related=(
            "mechanical/U-6003",
            "mechanical/U-6010",
            "mechanical/U-2005",
        ),
        formula=_formula,
    )
)
