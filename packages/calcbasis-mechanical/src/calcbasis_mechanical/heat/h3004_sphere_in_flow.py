"""mechanical/H-3004 — forced convection on a sphere."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._common import _ahtt, positive, scope_error, temperature
from ._convection import FLUID, prandtl, reynolds

CALC_ID = "mechanical/H-3004"


DROPS = Source(
    title="A theoretical investigation of the heating-up period of injected fuel droplets vaporizing in air, NACA TN 3179",
    publisher="M. M. El Wakil, O. A. Uyehara and P. S. Myers, National Advisory Committee for Aeronautics",
    year=1954,
    license_status="public_domain",
    section="Equation 5",
    url="https://ntrs.nasa.gov/citations/19930083914",
    note="Read for the equation of Ranz and Marshall and for taking the properties at the mean temperature of the film.",
)
WILL = _ahtt(
    "Problem 11.41",
    "Read for the equation of Will, Kruyt and Venner (2017) for a sphere in air at Reynolds numbers of 7800 to 290 000.",
)
SWITCH, TOP = 1000.0, 2.9e5


def _formula(v, ctx):
    d = v["diameter"] / 1000.0
    re, pr = reynolds(v, d), prandtl(v)
    if re > TOP:
        raise scope_error(CALC_ID, f"the Reynolds number {re:.4g} is above 290 000.", "Use a source for that range.")
    if re <= SWITCH:
        nu = 2.0 + 0.6 * math.sqrt(re) * pr ** (1.0 / 3.0)
    else:
        nu = 2.0 + (0.493 * math.sqrt(re) + 0.0011 * re) * (pr / 0.71) ** (1.0 / 3.0)
        if not 0.6 <= pr <= 1.0:
            ctx.warn(
                "other_fluid",
                "The equation for this Reynolds number was measured in air; its factor for the Prandtl number is an approximation.",
            )
    h = nu * v["conductivity"] / d
    return {
        "coefficient": h,
        "heat_flow": h * math.pi * d * d * (v["surface_temperature"] - v["fluid_temperature"]),
        "nusselt": nu,
        "reynolds": re,
        "prandtl": pr,
        "still_share": 2.0 / nu,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Forced convection on a sphere: heat transfer coefficient and heat",
        version="1.0.0",
        summary=(
            "Mean heat transfer coefficient and heat flow of a single ball, drop or round sensor in a stream of "
            "gas or liquid, from slow flow with a Nusselt number of 2 up to a Reynolds number of 290 000."
        ),
        keywords=(
            "forced convection sphere",
            "Nusselt number sphere",
            "Ranz Marshall correlation",
            "heat transfer ball in air stream",
            "droplet heat transfer coefficient",
            "cooling of steel balls in air",
            "球体强制对流",
            "圆球换热系数",
            "球的努塞尔数",
            "液滴传热系数",
            "钢球风冷",
        ),
        inputs=(
            positive("diameter", "Diameter of the sphere.", "mm", "D"),
            positive("velocity", "Velocity of the fluid relative to the sphere.", "m/s", "v"),
            *FLUID,
            temperature("surface_temperature", "Temperature of the surface of the sphere.", "t_w"),
            temperature("fluid_temperature", "Temperature of the fluid away from the sphere.", "t_f"),
        ),
        outputs=(
            Output("coefficient", "Mean heat transfer coefficient.", "W/(m**2*K)", "h"),
            Output("heat_flow", "Heat from the sphere to the fluid; negative for a sphere that is heated.", "W", "Q"),
            Output("nusselt", "Mean Nusselt number.", "1", "Nu"),
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("prandtl", "Prandtl number.", "1", "Pr"),
            Output("still_share", "Share of the still fluid, Nu = 2, in the coefficient.", "1", "f_0"),
        ),
        formulas=(
            "Re = ρ·v·D/μ, Pr = μ·c/k",
            "Nu = 2 + 0.6·Re^(1/2)·Pr^(1/3) (Re ≤ 1000)",
            "Nu = 2 + (0.493·Re^(1/2) + 0.0011·Re)·(Pr/0.71)^(1/3) (Re > 1000)",
            "h = Nu·k/D, f_0 = 2/Nu",
            "Q = h·π·D²·(t_w − t_f)",
        ),
        assumptions=(
            "A smooth single sphere far from walls and other bodies in a uniform stream.",
            "The properties of the fluid are those at the mean of the temperatures of surface and fluid.",
        ),
        limitations=(
            (
                "The second equation was measured in air from Re = 7800 on; the factor for other Prandtl numbers is "
                "an approximation, so a warning is given for other fluids. At Re = 1000 in air both equations agree "
                "within 2 %."
            ),
            (
                "Beds of particles are in mechanical/H-3304. Slow streams in which the warm fluid rises by itself "
                "need mechanical/H-3202 as well."
            ),
            "Evaporation of a drop takes up part of the heat and lowers the coefficient; that is not included.",
        ),
        sources=(
            DROPS,
            WILL,
        ),
        related=(
            "mechanical/H-3001",
            "mechanical/H-3202",
            "mechanical/H-3304",
        ),
        formula=_formula,
    )
)
