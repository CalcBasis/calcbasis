"""mechanical/S-6302 — minimum fluidization velocity."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DRAG_CORRELATION, FLUIDIZATION_TEST, WEN_YU, G, positive, terminal_velocity

CALC_ID = "mechanical/S-6302"


def _formula(v, ctx):
    d, rho, mu = v["particle_diameter"] / 1000.0, v["fluid_density"], v["fluid_viscosity"] / 1000.0
    delta = v["particle_density"] - rho
    if delta <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the particles must be denser than the fluid. No result is returned.",
            hint="Check whether the two densities were swapped.",
        )
    ar = rho * delta * G * d**3 / mu**2
    # the same as sqrt(33.7² + 0.0408·Ar) − 33.7, without loss of digits for fine particles
    re = 0.0408 * ar / (math.sqrt(33.7**2 + 0.0408 * ar) + 33.7)
    speed = re * mu / (rho * d)
    carry, _ = terminal_velocity(d, delta, rho, mu, CALC_ID)
    out = {
        "minimum_velocity": speed,
        "archimedes": ar,
        "minimum_reynolds": re,
        "terminal_velocity": carry,
        "velocity_window": carry / speed,
    }
    if v["bed_height"] is not None:
        out["bed_pressure_loss"] = (1.0 - v["void_fraction"]) * delta * G * v["bed_height"] / 1000.0
    if v["velocity"] is not None:
        out["fluidization_number"] = v["velocity"] / speed
        if v["velocity"] < speed:
            ctx.warn("bed_at_rest", "The velocity is too low; the bed stays at rest.")
        elif v["velocity"] > carry:
            ctx.warn("carried_out", "The velocity is above the terminal velocity: the particles are blown out.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Minimum fluidization velocity (Wen and Yu)",
        version="1.0.0",
        summary=(
            "Velocity at which a bed of particles starts to float in an upward gas or liquid flow, by the "
            "correlation of Wen and Yu, and the velocity that blows single particles out. With the pressure loss "
            "of the fluidized bed."
        ),
        keywords=(
            "fluidized bed",
            "minimum fluidization velocity",
            "Umf",
            "Wen and Yu",
            "Archimedes number",
            "incipient fluidization",
            "entrainment velocity bed",
            "流化床",
            "最小流化速度",
            "临界流化速度",
            "流化数",
            "带出速度",
        ),
        inputs=(
            positive("particle_diameter", "Mean diameter of the particles.", "mm", "d"),
            positive("particle_density", "Density of the particles, with their closed pores.", "kg/m**3", "ρ_p"),
            positive("fluid_density", "Density of the gas or liquid.", "kg/m**3", "ρ"),
            positive("fluid_viscosity", "Dynamic viscosity of the gas or liquid.", "mPa*s", "μ"),
            positive(
                "bed_height", "Height of the bed when it just floats, for the pressure loss.", "m", "H", required=False
            ),
            Param(
                "void_fraction",
                "Free volume over bed volume when it just floats.",
                symbol="ε",
                required=False,
                default=0.45,
                default_reason="usual for round particles",
                hard_min=0.2,
                hard_max=0.95,
            ),
            positive(
                "velocity", "Chosen velocity over the empty cross-section, to check it.", "m/s", "u", required=False
            ),
        ),
        outputs=(
            Output("minimum_velocity", "Velocity over the empty cross-section that just lifts the bed.", "m/s", "u_mf"),
            Output("terminal_velocity", "Velocity that carries single particles away.", "m/s", "u_t"),
            Output("velocity_window", "Terminal velocity over the minimum velocity.", "1", "x_w"),
            Output("bed_pressure_loss", "Pressure loss of the floating bed.", "kPa", "Δp"),
            Output("fluidization_number", "Chosen velocity over the minimum velocity.", "1", "n_f"),
            Output("archimedes", "Archimedes number.", "1", "Ar"),
            Output("minimum_reynolds", "Reynolds number at the minimum velocity.", "1", "Re_mf"),
        ),
        formulas=(
            "Ar = ρ·(ρ_p − ρ)·g·d³/μ²",
            "Re_mf = √(33.7² + 0.0408·Ar) − 33.7",
            "u_mf = Re_mf·μ/(ρ·d)",
            "u_t: terminal velocity as in mechanical/S-1001, x_w = u_t/u_mf",
            "Δp = (1 − ε)·(ρ_p − ρ)·g·H",
            "n_f = u/u_mf",
        ),
        assumptions=(("Particles of about one size and nearly round, in an even flow."),),
        limitations=(
            (
                "Measured velocities of one test series were 7 to 13 % below this correlation; it can be off by "
                "more for odd shapes and wide size ranges."
            ),
            ("Very fine, sticky powders do not fluidize evenly at all."),
        ),
        sources=(
            WEN_YU,
            FLUIDIZATION_TEST,
            DRAG_CORRELATION,
        ),
        related=(
            "mechanical/S-6301",
            "mechanical/S-1001",
        ),
        formula=_formula,
    )
)
