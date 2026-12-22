"""mechanical/S-3001 — settling or rise of droplets in another liquid."""

from __future__ import annotations

from calcbasis import Calculation, Check, Output, register

from ._common import DECANTER_LECTURE, NPTEL_DROPS, G, positive

CALC_ID = "mechanical/S-3001"


def _formula(v, ctx):
    d, mu = v["droplet_diameter"] * 1e-6, v["continuous_viscosity"] / 1000.0
    rho, difference = v["continuous_density"], v["droplet_density"] - v["continuous_density"]
    stokes = G * d**2 * abs(difference) / (18.0 * mu)
    re = rho * stokes * d / mu
    if difference < 0.0:
        ctx.warn("rises", "The droplets are lighter than the liquid around them, so they rise.")
    if re > 1.0:
        ctx.warn("beyond_stokes", f"The Reynolds number is {re:.3g}: above 1 the droplets are slower than shown.")
    out = {"settling_velocity": stokes, "reynolds": re, "meter_time": 1.0 / stokes / 60.0}
    if v["droplet_viscosity"] is not None:
        inner = v["droplet_viscosity"] / 1000.0
        factor = 3.0 * (mu + inner) / (2.0 * mu + 3.0 * inner)
        out["mobile_factor"] = factor
        out["mobile_velocity"] = factor * stokes
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Settling velocity of droplets in another liquid",
        version="1.0.0",
        summary=(
            "How fast droplets of one liquid sink or rise in another one, as oil in water or water in oil, by "
            "Stokes' law. With the viscosity of the droplet it also gives the faster velocity of a clean drop "
            "with a moving surface (Hadamard-Rybczynski)."
        ),
        keywords=(
            "oil droplet rise velocity",
            "water droplet settling in oil",
            "liquid-liquid settling",
            "Hadamard-Rybczynski",
            "droplet in liquid Stokes",
            "油滴上浮速度",
            "水滴沉降",
            "液液分离",
            "油水分离",
            "液滴在液体中沉降",
        ),
        inputs=(
            positive("droplet_diameter", "Diameter of the droplets; 150 µm is common in decanter design.", "um", "d"),
            positive("droplet_density", "Density of the droplets.", "kg/m**3", "ρ_d"),
            positive("continuous_density", "Density of the liquid around them.", "kg/m**3", "ρ_c"),
            positive("continuous_viscosity", "Dynamic viscosity of the liquid around them.", "mPa*s", "μ_c"),
            positive(
                "droplet_viscosity",
                "Dynamic viscosity of the droplets, for the drop with a moving surface.",
                "mPa*s",
                "μ_d",
                required=False,
            ),
        ),
        checks=(
            Check(
                "density_difference",
                "hard",
                "The two liquids must have different densities",
                lambda v: v["droplet_density"] != v["continuous_density"],
                hint="Liquids of equal density do not separate by gravity; check the two densities.",
            ),
        ),
        outputs=(
            Output("settling_velocity", "Velocity of the droplets by Stokes' law; use this for sizing.", "m/s", "u_d"),
            Output("mobile_velocity", "Velocity of a clean drop with a moving surface.", "m/s", "u_m"),
            Output("mobile_factor", "Gain from the moving surface, 1 to 1.5.", "1", "k_m"),
            Output("reynolds", "Reynolds number of the droplet.", "1", "Re"),
            Output("meter_time", "Time for one metre.", "min", "t_1"),
        ),
        formulas=(
            "u_d = g·d²·|ρ_d − ρ_c|/(18·μ_c)",
            "Re = ρ_c·u_d·d/μ_c",
            "k_m = 3·(μ_c + μ_d)/(2·μ_c + 3·μ_d), u_m = k_m·u_d",
            "t_1 = 1 m/u_d",
        ),
        assumptions=(("Single round droplets in slow flow (Reynolds number below about 1), far from walls."),),
        limitations=(
            (
                "Small droplets and drops with surfactants or dirt on them behave like rigid balls: do not count "
                "on the faster velocity."
            ),
            ("Emulsions settle far more slowly; test a sample."),
        ),
        sources=(
            DECANTER_LECTURE,
            NPTEL_DROPS,
        ),
        related=(
            "mechanical/S-3002",
            "mechanical/S-3004",
            "mechanical/S-1001",
        ),
        formula=_formula,
    )
)
