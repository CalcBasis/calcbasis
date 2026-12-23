"""mechanical/D-6007 — flow of a liquid through a leaching bed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ERGUN_BED, G, positive, scope_error, share

CALC_ID = "mechanical/D-6007"


def _formula(v, ctx):
    voids = v["bed_voidage"]
    if not 0.0 < voids < 1.0:
        raise scope_error(CALC_ID, "a bed has voids and solid.", "Give a share between 0 and 1, often near 0.4.")
    size = v["particle_size"] * 1e-6 * v["sphericity"]
    if size <= 0.0:
        raise scope_error(CALC_ID, "the particles have no size.", "The sphericity is 1 for spheres.")
    mu, rho, height = v["viscosity"] / 1000.0, v["density"], v["bed_height"]
    drive = rho * G * (height + v["liquid_above"]) + v["pressure_difference"] * 1000.0  # Pa
    linear = 150.0 * mu * (1.0 - voids) ** 2 / (voids**3 * size**2)
    square = 1.75 * rho * (1.0 - voids) / (voids**3 * size)
    slope = drive / height
    # positive root of square·u² + linear·u = slope, written without cancellation
    u = 2.0 * slope / (linear + math.sqrt(linear**2 + 4.0 * square * slope))
    out = {
        "superficial_velocity": u * 3600.0,
        "pore_velocity": u / voids * 3600.0,
        "residence_time": height * voids / u / 3600.0,
        "permeability": mu / linear,
        "driving_pressure": drive / 1000.0,
        "viscous_share": linear * u / slope,
        "bed_reynolds": rho * u * size / (mu * (1.0 - voids)),
    }
    if v["bed_area"] is not None:
        out["liquid_flow"] = u * 3600.0 * v["bed_area"]
    if v["liquid_per_solid"] is not None:
        solid = height * (1.0 - voids) * v["solid_density"]  # kg/m²
        out["percolation_time"] = solid * v["liquid_per_solid"] / rho / u / 3600.0
    if v["particle_size"] < 100.0:
        ctx.warn("fine_solid", "Fine solids swell, move and block the bed; measure the flow in a test.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Percolation rate through a leaching bed",
        version="1.0.0",
        summary=(
            "Speed at which a liquid runs through a bed of solids under its own weight and a pressure, with the "
            "contact time and the time to pass a wanted amount of liquid."
        ),
        keywords=(
            "percolation leaching",
            "liquid flow through a bed",
            "percolator",
            "solvent drainage",
            "heap or vat leaching flow",
            "渗滤浸取",
            "渗滤速度",
            "浸出槽",
            "溶剂渗透",
            "固定床浸取",
        ),
        inputs=(
            positive("bed_height", "Height of the bed.", "m", "H"),
            Param(
                "liquid_above",
                "Height of the liquid above the bed.",
                unit="m",
                symbol="h_o",
                required=False,
                default=0.0,
                default_reason="the liquid just covers the bed",
                hard_min=0.0,
            ),
            Param(
                "pressure_difference",
                "Pressure above the liquid minus that below the bed.",
                unit="kPa",
                symbol="Δp",
                required=False,
                default=0.0,
                default_reason="both sides open",
                hard_min=0.0,
            ),
            positive("particle_size", "Mean particle size by volume over surface.", "um", "d_p"),
            share(
                "sphericity",
                "Surface of a sphere of the same volume over that of the particle.",
                "ψ",
                required=False,
                default=1.0,
                default_reason="round particles",
            ),
            share("bed_voidage", "Voids of the bed.", "ε"),
            positive("density", "Density of the liquid.", "kg/m**3", "ρ"),
            positive("viscosity", "Viscosity of the liquid.", "mPa*s", "μ"),
            positive("bed_area", "Area of the bed.", "m**2", "A", required=False),
            positive("liquid_per_solid", "Liquid to pass per kg of solid.", "1", "R_s", required=False),
            positive(
                "solid_density",
                "Density of the solid particles, for the amount of solid.",
                "kg/m**3",
                "ρ_s",
                required=False,
                default=2650.0,
                default_reason="quartz, only used for the percolation time",
            ),
        ),
        outputs=(
            Output("superficial_velocity", "Flow per area of the bed.", "m/h", "u"),
            Output("pore_velocity", "Speed of the liquid between the particles.", "m/h", "u_ε"),
            Output("residence_time", "Time of the liquid in the bed.", "hour", "t_r"),
            Output("permeability", "Permeability of the bed.", "m**2", "k_p"),
            Output("driving_pressure", "Pressure that drives the liquid.", "kPa", "p_t"),
            Output("viscous_share", "Share of the loss that is due to viscosity.", "1", "y_v"),
            Output("bed_reynolds", "Reynolds number of the bed.", "1", "Re_b"),
            Output("liquid_flow", "Flow of the liquid.", "m**3/h", "Q"),
            Output("percolation_time", "Time to pass the wanted liquid.", "hour", "t_p"),
        ),
        formulas=(
            "p_t = ρ·g·(H + h_o)/1000 + Δp",
            "1000·p_t/H = 150·μ·(1 − ε)²·u/[ε³·(ψ·d_p)²] + 1.75·ρ·(1 − ε)·u²/(ε³·ψ·d_p)",
            "k_p = ε³·(ψ·d_p)²/[150·(1 − ε)²], y_v = viscous part/whole",
            "u_ε = u/ε, t_r = H·ε/u",
            "Re_b = ρ·u·ψ·d_p/[μ·(1 − ε)], Q = u·A",
            "t_p = H·(1 − ε)·ρ_s·R_s/(ρ·u)",
        ),
        assumptions=(
            ("The bed is full of liquid, even and does not move."),
            ("The liquid drains freely below the bed; the support has no resistance."),
        ),
        limitations=(
            (
                "A few percent of fines or a few points of voids change the flow several times. A test with a "
                "tube of the real solid is much better."
            ),
            ("A trickling bed that is not full of liquid follows other laws."),
        ),
        sources=(ERGUN_BED,),
        related=(
            "mechanical/S-6301",
            "mechanical/D-6001",
            "mechanical/D-6005",
            "mechanical/D-3308",
        ),
        formula=_formula,
    )
)
