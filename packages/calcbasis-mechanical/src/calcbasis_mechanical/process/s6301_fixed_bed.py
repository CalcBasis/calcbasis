"""mechanical/S-6301 — pressure loss of a fixed bed."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ERGUN, G, positive, share

CALC_ID = "mechanical/S-6301"


def _formula(v, ctx):
    d = v["particle_diameter"] / 1000.0 * v["sphericity"]
    e, u, mu, rho = v["void_fraction"], v["superficial_velocity"], v["viscosity"] / 1000.0, v["density"]
    viscous = 150.0 * mu * (1.0 - e) ** 2 * u / (e**3 * d**2)
    inertial = 1.75 * (1.0 - e) * rho * u**2 / (e**3 * d)
    length = v["bed_length"]
    re = rho * u * d / (mu * (1.0 - e))
    if re > 2300.0:
        ctx.warn("high_reynolds", f"The bed Reynolds number is {re:.3g}; above 2300 the equation was not tested.")
    out = {
        "pressure_loss": (viscous + inertial) * length / 1000.0,
        "gradient": (viscous + inertial) / 1000.0,
        "viscous_share": viscous / (viscous + inertial),
        "bed_reynolds": re,
        "contact_time": length * e / u,
    }
    if v["particle_density"] is not None:
        lift = (1.0 - e) * (v["particle_density"] - rho) * G
        if lift > 0.0:
            out["lift_ratio"] = (viscous + inertial) / lift
            if out["lift_ratio"] >= 1.0:
                ctx.warn("bed_lifts", "With upward flow the pressure loss carries the weight of the bed: it fluidizes.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure loss through a fixed bed of particles (Ergun)",
        version="1.0.0",
        summary=(
            "Pressure loss of a gas or liquid that flows through a packed bed of catalyst, sand, adsorbent or "
            "filter medium, by the Ergun equation. With the share of friction, the time in the bed, and whether "
            "upward flow would lift it."
        ),
        keywords=(
            "Ergun equation",
            "packed bed",
            "fixed bed pressure loss",
            "catalyst bed",
            "adsorber bed",
            "sand filter bed",
            "porous bed flow",
            "固定床压降",
            "厄贡方程",
            "填充床",
            "催化剂床层",
            "吸附床阻力",
        ),
        inputs=(
            positive("superficial_velocity", "Flow over the empty cross-section of the vessel.", "m/s", "u"),
            positive("bed_length", "Depth of the bed in the direction of flow.", "m", "L"),
            positive("particle_diameter", "Diameter of the particles, or of the ball of equal volume.", "mm", "d"),
            Param(
                "void_fraction",
                "Free volume over bed volume; about 0.4 for balls poured in.",
                symbol="ε",
                hard_min=0.1,
                hard_max=0.95,
                soft_min=0.3,
                soft_max=0.6,
                range_reason="beds of poured particles have 0.35 to 0.5",
            ),
            positive("density", "Density of the fluid.", "kg/m**3", "ρ"),
            positive("viscosity", "Dynamic viscosity of the fluid.", "mPa*s", "μ"),
            share(
                "sphericity",
                "Surface of the ball of equal volume over the surface of the particle.",
                "φ",
                required=False,
                default=1.0,
                default_reason="round particles",
            ),
            positive(
                "particle_density",
                "Density of the particles, to check whether upward flow lifts the bed.",
                "kg/m**3",
                "ρ_p",
                required=False,
            ),
        ),
        outputs=(
            Output("pressure_loss", "Pressure loss over the bed.", "kPa", "Δp"),
            Output("gradient", "Pressure loss per metre of bed.", "kPa/m", "G_p"),
            Output("viscous_share", "Share of the viscous term.", "1", "x_μ"),
            Output("bed_reynolds", "Reynolds number of the bed.", "1", "Re_b"),
            Output("contact_time", "Time of the fluid in the voids.", "s", "t_v"),
            Output("lift_ratio", "Pressure loss over the weight of the bed in the fluid; 1 lifts it.", "1", "x_l"),
        ),
        formulas=(
            "Δp/L = 150·μ·(1 − ε)²·u/(ε³·(φ·d)²) + 1.75·(1 − ε)·ρ·u²/(ε³·φ·d)",
            "G_p = Δp/L",
            "Re_b = ρ·u·φ·d/[μ·(1 − ε)]",
            "x_μ: first term over the sum",
            "t_v = ε·L/u",
            "x_l = G_p/[(1 − ε)·(ρ_p − ρ)·g]",
        ),
        assumptions=(("Even bed, constant fluid density, vessel much wider than the particles."),),
        limitations=(
            ("If a gas loses more than about a tenth of its absolute pressure, calculate in layers."),
            (
                "The void fraction acts with its third power: a small error matters. Dust and broken particles "
                "raise the loss with time."
            ),
            ("Grids, supports and layers of balls add their own loss."),
        ),
        sources=(ERGUN,),
        related=(
            "mechanical/S-6302",
            "mechanical/S-1001",
        ),
        formula=_formula,
    )
)
