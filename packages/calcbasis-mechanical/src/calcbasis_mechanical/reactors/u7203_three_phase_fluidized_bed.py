"""mechanical/U-7203 — three-phase fluidized bed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._bubbles import GRAVITY
from ._common import positive, scope_error

CALC_ID = "mechanical/U-7203"


def _formula(v, ctx):
    # The correlations of the source hold in cm, g, s and poise.
    liquid, gas, d = 100.0 * v["liquid_velocity"], 100.0 * v["gas_velocity"], v["particle_diameter"] / 10.0
    heavy, rho, mu = v["particle_density"] / 1000.0, v["liquid_density"] / 1000.0, v["liquid_viscosity"] / 100.0
    if heavy <= rho:
        raise scope_error(CALC_ID, "the particles are not denser than the liquid.", "Check the densities.")
    g = 100.0 * GRAVITY
    galilei = d**3 * rho**2 * g / mu**2
    solid = 1.0 - 1.03 * (liquid**2 / (g * d)) ** 0.094 * galilei**-0.026
    solid_all = 1.0 - 1.53 * (rho * liquid * d / mu) ** 0.275 * galilei**-0.171
    bubbles = 0.15 * (gas**5 * rho / (liquid * v["surface_tension"] * g)) ** 0.1
    rest = 1.0 - solid - bubbles
    if solid <= 0.0 or rest <= 0.0:
        raise scope_error(
            CALC_ID, "the correlations leave no room for one of the phases.", "Particles would be carried out."
        )
    if solid > 0.65:
        raise scope_error(
            CALC_ID, "the correlation gives more solid than a packed bed holds.", "The bed is not fluidized."
        )
    out = {
        "solid_share": solid,
        "gas_share": bubbles,
        "liquid_share": rest,
        "liquid_share_direct": 0.45 * liquid**0.269 * gas**-0.146 * (heavy - rho) ** -1.072,
        "minimum_velocity": 0.014 * heavy**3.70 * mu**-0.473 / 100.0,
        "pressure_gradient": 1000.0 * GRAVITY * (heavy * solid + rho * rest),
    }
    if 0.0 < solid_all < 1.0:
        out["solid_share_all"] = solid_all
    if v["solid_mass"] is not None and v["bed_diameter"] is not None:
        section = math.pi * v["bed_diameter"] ** 2 / 4.0
        out["bed_height"] = v["solid_mass"] / (section * v["particle_density"] * solid)
    ranges = (
        (liquid, 1.0, 8.3),
        (gas, 3.5, 14.0),
        (v["particle_diameter"], 4.0, 6.0),
        (v["liquid_viscosity"], 0.9, 11.5),
    )
    if any(not low * (1.0 - 1e-9) <= x <= high * (1.0 + 1e-9) for x, low, high in ranges):
        ctx.warn("outside_tests", "A value lies outside of the tests of the source: the result is an extrapolation.")
    if v["liquid_velocity"] < out["minimum_velocity"]:
        ctx.warn(
            "not_fluidized", "The liquid is slower than at the start of fluidization by the formula of the source."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Three-phase fluidized bed: shares of solid, liquid and gas and bed height",
        version="1.0.0",
        summary=(
            "Shares of solid, liquid and gas in a bed of particles fluidized by liquid and gas together, by the "
            "correlations of tests at Oak Ridge, with the height of the expanded bed and the liquid velocity that "
            "starts it."
        ),
        keywords=(
            "three phase fluidized bed",
            "ebullated bed",
            "bed expansion gas liquid solid",
            "phase holdup",
            "minimum fluidization liquid",
            "三相流化床",
            "沸腾床",
            "相含率",
            "床层膨胀",
            "最小流化液速",
        ),
        inputs=(
            positive("liquid_velocity", "Superficial velocity of the liquid.", "m/s", "u_L"),
            positive("gas_velocity", "Superficial velocity of the gas.", "m/s", "u_G"),
            positive("particle_diameter", "Diameter of the particles.", "mm", "d_p"),
            positive("particle_density", "Density of the particles.", "kg/m**3", "ρ_S"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
            positive("liquid_viscosity", "Viscosity of the liquid.", "mPa*s", "μ_L"),
            positive("surface_tension", "Surface tension of the liquid.", "mN/m", "σ_L"),
            positive("solid_mass", "Mass of the particles, for the height.", "kg", "m_S", required=False),
            positive("bed_diameter", "Diameter of the bed, for the height.", "m", "D_t", required=False),
        ),
        outputs=(
            Output("solid_share", "Share of the solid, from the correlation of the Oak Ridge tests.", "1", "ε_S"),
            Output(
                "solid_share_all",
                "Share of the solid, from the correlation of all tests that the report collects.",
                "1",
                "ε_Sa",
            ),
            Output("gas_share", "Share of the gas.", "1", "ε_G"),
            Output("liquid_share", "Share of the liquid: what is left.", "1", "ε_L"),
            Output("liquid_share_direct", "Share of the liquid by its own correlation, as a check.", "1", "ε_La"),
            Output("minimum_velocity", "Liquid velocity at which the bed starts to fluidize.", "m/s", "u_mf"),
            Output("bed_height", "Height of the expanded bed.", "m", "H_b"),
            Output("pressure_gradient", "Weight of the three phases per height.", "Pa/m", "p_z"),
        ),
        formulas=(
            "1 − ε_S = 1.03·Fr^0.094·Ga^(−0.026)",
            "1 − ε_Sa = 1.53·Re^0.275·Ga^(−0.171)",
            "Fr = u_L²/(g·d_p), Ga = d_p³·ρ_L²·g/μ_L², Re = ρ_L·u_L·d_p/μ_L",
            "ε_G = 0.15·[u_G⁵·ρ_L/(u_L·σ_L·g)]^0.100, ε_L = 1 − ε_S − ε_G",
            "ε_La = 0.45·u_L^0.269·u_G^(−0.146)·(ρ_S − ρ_L)^(−1.072), in cm, g and s",
            "u_mf = 0.014·ρ_S^3.70·μ_L^(−0.473), in cm, g, s and poise",
            "H_b = 4·m_S/(π·D_t²·ρ_S·ε_S), p_z = g·(ρ_S·ε_S + ρ_L·ε_L)",
        ),
        assumptions=(
            "Liquid and gas flow upwards; the gas is spread in bubbles and the liquid carries the bed.",
            "The weight of the gas is neglected.",
        ),
        limitations=(
            (
                "The Oak Ridge tests used glass beads of about 5 mm, water with glycerine of 0.9 to 11.5 mPa·s, "
                "liquid at 1.0 to 8.3 cm/s and gas at 3.5 to 14 cm/s. Light porous catalyst lies outside of that."
            ),
            "Mean errors of the report: 0.018 for the solid, 0.056 for the gas, 0.058 for the liquid.",
            "Small particles can make the bed shrink when gas is let in; this is not covered.",
            "The formula for the start of fluidization has no particle size in it: use it for about 5 mm only.",
        ),
        sources=(
            Source(
                title="ORNL/MIT-219, Mass transfer and hydrodynamics in three-phase fluidized beds (report of the MIT School of Chemical Engineering Practice)",
                publisher="Oak Ridge National Laboratory",
                license_status="public_domain",
                section="Results and appendix",
                url="https://www.osti.gov/servlets/purl/7358606",
                note="Read for the correlations, their errors and the range of the tests.",
            ),
        ),
        related=(
            "mechanical/U-7201",
            "mechanical/U-6201",
            "mechanical/U-7001",
            "mechanical/S-6302",
        ),
        formula=_formula,
    )
)
