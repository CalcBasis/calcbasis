"""mechanical/U-6003 — Thiele modulus and effectiveness factor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, one_of, positive, scope_error
from ._particles import DIFFUSION_CHAPTER, DIFFUSIVITY, PARTICLE_BALANCE, effectiveness, order

CALC_ID = "mechanical/U-6003"


def _formula(v, ctx):
    n = v["order"]
    if 0.0 < n < 1.0:
        raise scope_error(CALC_ID, "orders between 0 and 1 are not covered.", "Use 0, or 1 to 3.")
    size = v["size"] / 1000.0 * (3.0 if v["shape"] == "other" else 1.0)
    diffusivity = v["diffusivity"] / 1e4
    concentration = v["surface_concentration"]
    if one_of(CALC_ID, v, ("rate_constant", "intrinsic_rate")) == "rate_constant":
        if n != 1.0:
            raise scope_error(CALC_ID, "the rate constant in 1/s is for order 1.", "Give intrinsic_rate.")
        constant = v["rate_constant"]
        intrinsic = None if concentration is None else constant * concentration
    else:
        if concentration is None:
            raise missing(CALC_ID, "the rate needs its concentration.", "Give surface_concentration.")
        intrinsic = v["intrinsic_rate"]
        constant = intrinsic / concentration
    phi = size * math.sqrt(constant / diffusivity)
    eta, centre = effectiveness(v["shape"], n, phi)
    out = {"modulus": phi, "effectiveness": eta}
    if centre is not None:
        out["centre_share"] = centre
        if centre == 0.0:
            ctx.warn("dead_core", "The reactant is used up before the centre; the core does not work.")
    if intrinsic is not None:
        out["rate"] = eta * intrinsic
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thiele modulus and effectiveness factor of a catalyst particle",
        version="1.0.0",
        summary=(
            "Thiele modulus and internal effectiveness factor of a slab, a long cylinder, a sphere or a particle "
            "of any shape for a reaction of order 0 or 1 to 3, with the rate per volume and the concentration at "
            "the centre."
        ),
        keywords=(
            "Thiele modulus",
            "effectiveness factor",
            "internal diffusion limitation",
            "catalyst pellet",
            "pore diffusion resistance",
            "diffusion and reaction",
            "dead core",
            "西勒模数",
            "内扩散",
            "有效因子",
            "催化剂粒径",
            "内扩散有效因子",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the particle; other: any shape by its volume over its outer surface.",
                kind="choice",
                choices=("sphere", "cylinder", "slab", "other"),
                default="sphere",
                default_reason="also fits grains and short pellets",
            ),
            positive(
                "size",
                "Radius of the sphere or long cylinder, half thickness of the slab, or for other shapes volume over outer surface.",
                "mm",
                "R",
            ),
            DIFFUSIVITY,
            order(),
            positive(
                "rate_constant",
                "First order rate constant per volume of particle. Give this, or intrinsic_rate with surface_concentration.",
                "1/s",
                "k_v",
                required=False,
            ),
            positive(
                "intrinsic_rate",
                "Rate per volume of particle at the concentration of the surface, without diffusion.",
                "mol/(m**3*s)",
                "r_s",
                required=False,
            ),
            positive(
                "surface_concentration",
                "Concentration at the outer surface of the particle.",
                "mol/m**3",
                "C_s",
                required=False,
            ),
        ),
        outputs=(
            Output("modulus", "Thiele modulus with the size R, or 3·R for other shapes.", "1", "φ"),
            Output("effectiveness", "Rate over the rate without diffusion resistance.", "1", "η"),
            Output("centre_share", "Concentration at the centre over that at the surface.", "1", "y_c"),
            Output("rate", "Rate per volume of particle.", "mol/(m**3*s)", "r_v"),
        ),
        formulas=(
            "φ² = k_v·R²/D_e for order 1, φ² = r_s·R²/(D_e·C_s) for any order, r_s = k·C_s^n",
            (
                "order 1: η = 3·(φ·coth φ − 1)/φ² for the sphere, tanh φ/φ for the slab, 2·I_1(φ)/[φ·I_0(φ)] for the "
                "cylinder"
            ),
            (
                "other orders: y″ + (a/x)·y′ = φ²·y^n, y(1) = 1, y′(0) = 0, η = (a + 1)·y′(1)/φ², a = 0, 1, 2 for "
                "slab, cylinder, sphere"
            ),
            "r_v = η·r_s",
        ),
        assumptions=(
            (
                "Steady state, one temperature in the whole particle, no change in the number of moles, effective "
                "diffusivity constant."
            ),
            (
                "Other shapes count as a sphere with the same volume over surface. This is exact for small and for "
                "large moduli and at most about 15 % off between them."
            ),
        ),
        limitations=(
            "Orders between 0 and 1 are not covered.",
            "Heat of reaction can make the inside hotter and the effectiveness factor larger than 1.",
            "The surface concentration is lower than that of the fluid if outer transfer is slow; see U-6007.",
        ),
        sources=(
            DIFFUSION_CHAPTER,
            PARTICLE_BALANCE,
        ),
        related=(
            "mechanical/U-6001",
            "mechanical/U-6007",
            "mechanical/U-6008",
            "mechanical/U-2201",
        ),
        formula=_formula,
    )
)
