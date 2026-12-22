"""mechanical/S-1001 — terminal velocity of a droplet or particle."""

from __future__ import annotations

from calcbasis import Calculation, Check, Output, register

from ._common import DRAG_CORRELATION, FLAGAN, G, drag_coefficient, positive, terminal_velocity

CALC_ID = "mechanical/S-1001"


def _formula(v, ctx):
    d, rho, mu = v["particle_diameter"] * 1e-6, v["fluid_density"], v["fluid_viscosity"] / 1000.0
    delta = abs(v["particle_density"] - rho)
    w, re = terminal_velocity(d, delta, rho, mu, CALC_ID)
    stokes = G * d**2 * delta / (18.0 * mu)
    if v["particle_density"] < rho:
        ctx.warn("rises", "The particle is lighter than the fluid, so it rises with this velocity.")
    if d < 3e-6 and rho < 100.0:
        ctx.warn("slip", "Below about 3 µm particles slip between the gas molecules and settle faster than shown.")
    return {
        "terminal_velocity": w,
        "reynolds": re,
        "drag_coefficient": drag_coefficient(re),
        "stokes_velocity": stokes,
        "stokes_ratio": w / stokes,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Terminal settling velocity of a droplet or particle",
        version="1.0.0",
        summary=(
            "How fast a single round droplet or particle falls or rises in a still gas or liquid. The drag "
            "formula covers slow (Stokes), intermediate and fast (Newton) flow without choosing a range by hand. "
            "With the Reynolds number, the drag coefficient and the comparison with Stokes' law."
        ),
        keywords=(
            "terminal velocity",
            "settling velocity",
            "Stokes law",
            "drag coefficient sphere",
            "droplet settling",
            "particle settling",
            "Newton regime",
            "沉降速度",
            "终端速度",
            "斯托克斯公式",
            "阻力系数",
            "液滴沉降",
            "颗粒沉降",
        ),
        inputs=(
            positive("particle_diameter", "Diameter of the droplet or particle.", "um", "d"),
            positive("particle_density", "Density of the droplet or particle.", "kg/m**3", "ρ_p"),
            positive("fluid_density", "Density of the gas or liquid around it.", "kg/m**3", "ρ"),
            positive("fluid_viscosity", "Dynamic viscosity of the gas or liquid around it.", "mPa*s", "μ"),
        ),
        checks=(
            Check(
                "density_difference",
                "hard",
                "The particle and the fluid must have different densities",
                lambda v: v["particle_density"] != v["fluid_density"],
                hint="With equal densities the particle floats in place; check the two densities.",
            ),
        ),
        outputs=(
            Output("terminal_velocity", "Steady velocity in the still fluid.", "m/s", "w"),
            Output("reynolds", "Reynolds number of the particle; Stokes' law holds well below 1.", "1", "Re"),
            Output("drag_coefficient", "Drag coefficient at that velocity.", "1", "C_D"),
            Output("stokes_velocity", "Velocity that Stokes' law would give.", "m/s", "w_S"),
            Output("stokes_ratio", "Velocity over the one from Stokes' law.", "1", "x_S"),
        ),
        formulas=(
            "w = √[4·g·d·|ρ_p − ρ|/(3·C_D·ρ)]",
            "Re = ρ·w·d/μ",
            "C_D = 24/Re·(1 + 0.152·Re^0.677) + 0.417/(1 + 5070·Re^−0.94)",
            "w_S = g·d²·|ρ_p − ρ|/(18·μ), x_S = w/w_S",
        ),
        assumptions=(
            (
                "A single smooth, rigid sphere in still fluid, far from walls and other particles, at its steady "
                "velocity."
            ),
        ),
        limitations=(
            (
                "Large drops flatten and break up; gas bubbles and clean drops in liquid can move faster than "
                "rigid spheres (mechanical/S-3001)."
            ),
            ("Crowded particles hinder each other and settle more slowly."),
            ("Reynolds numbers up to 200,000."),
        ),
        sources=(
            DRAG_CORRELATION,
            FLAGAN,
        ),
        related=(
            "mechanical/S-1005",
            "mechanical/S-1003",
            "mechanical/S-2101",
            "mechanical/S-3001",
            "mechanical/F-7003",
        ),
        formula=_formula,
    )
)
