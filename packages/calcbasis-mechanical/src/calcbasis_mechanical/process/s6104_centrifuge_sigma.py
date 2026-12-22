"""mechanical/S-6104 — sigma of a sedimenting centrifuge."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, register

from ._common import DISC_STACK, HOLDICH_CENTRIFUGE, MECHANICS, G, positive

CALC_ID = "mechanical/S-6104"


def need(v, *names: str) -> None:
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a centrifuge of the type {v['centrifuge_type']} needs {', '.join(missing)}.",
            hint="Tubular bowls and decanters need bowl_length, disc stacks need discs and disc_angle.",
        )


def _formula(v, ctx):
    omega = v["speed"] * 2.0 * math.pi / 60.0
    r1, r2 = v["inner_radius"] / 1000.0, v["outer_radius"] / 1000.0
    if r1 >= r2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inner radius must be smaller than the outer radius.",
            hint="The inner radius is that of the liquid surface, or of the inner edge of the discs.",
        )
    if v["centrifuge_type"] == "tubular":
        need(v, "bowl_length")
        sigma = math.pi * v["bowl_length"] / 1000.0 * (r2**2 - r1**2) * omega**2 / (G * math.log(r2 / r1))
    else:
        need(v, "discs", "disc_angle")
        cot = 1.0 / math.tan(math.radians(v["disc_angle"]))
        sigma = 2.0 * math.pi * v["discs"] * omega**2 * (r2**3 - r1**3) * cot / (3.0 * G)
    mu = v["fluid_viscosity"] / 1000.0
    delta = v["particle_density"] - v["fluid_density"]
    w = G * (v["particle_diameter"] * 1e-6) ** 2 * delta / (18.0 * mu)
    useful = v["machine_efficiency"] * sigma
    out = {
        "sigma": sigma,
        "capacity": useful * w * 3600.0,
        "gravity_velocity": w,
        "g_force": omega**2 * r2 / G,
    }
    re = v["fluid_density"] * w * out["g_force"] * v["particle_diameter"] * 1e-6 / mu
    if re > 1.0:
        ctx.warn("beyond_stokes", "At the wall the particle is faster than Stokes' law allows; capacity is less.")
    if v["flow"] is not None:
        w0 = v["flow"] / 3600.0 / useful
        out["smallest_removed"] = 1e6 * math.sqrt(18.0 * mu * w0 / (G * delta))
        out["needed_sigma"] = v["flow"] / 3600.0 / (v["machine_efficiency"] * w)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Centrifuge capacity from the sigma value",
        version="1.0.0",
        summary=(
            "Settling area in still liquid that a tubular bowl, decanter or disc stack centrifuge is worth, and "
            "the flow it clears of particles of a given size. For a given flow, the smallest particle that is "
            "removed completely."
        ),
        keywords=(
            "centrifuge sigma factor",
            "equivalent settling area",
            "disc stack centrifuge",
            "tubular bowl centrifuge",
            "decanter centrifuge capacity",
            "centrifuge scale-up",
            "离心机当量沉降面积",
            "碟式离心机",
            "管式离心机",
            "离心机处理量",
            "离心沉降",
        ),
        inputs=(
            Param(
                "centrifuge_type",
                "tubular: cylindrical bowl or decanter; disc_stack: stack of conical discs.",
                kind="choice",
                choices=("tubular", "disc_stack"),
            ),
            positive("speed", "Speed of the bowl.", "rpm", "N"),
            positive("outer_radius", "Inside radius of the bowl, or outer radius of the discs.", "mm", "r_2"),
            positive("inner_radius", "Radius of the liquid surface, or inner radius of the discs.", "mm", "r_1"),
            positive("bowl_length", "Length of the liquid in a tubular bowl or decanter.", "mm", "L", required=False),
            positive("discs", "Number of gaps between the discs.", "1", "z", required=False, whole=True),
            Param(
                "disc_angle",
                "Angle between the discs and the axis of rotation.",
                unit="deg",
                symbol="β",
                required=False,
                hard_min=10.0,
                hard_max=80.0,
            ),
            positive("particle_diameter", "Diameter of the particles or droplets.", "um", "d"),
            positive("particle_density", "Density of the particles.", "kg/m**3", "ρ_p"),
            positive("fluid_density", "Density of the liquid.", "kg/m**3", "ρ"),
            positive("fluid_viscosity", "Dynamic viscosity of the liquid (water at 20 °C: 1 mPa·s).", "mPa*s", "μ"),
            positive("flow", "Flow to be cleared.", "m**3/h", "Q", required=False),
            positive(
                "machine_efficiency",
                "Share of the theoretical sigma that the machine reaches.",
                "1",
                "η_m",
                required=False,
                default=1.0,
                default_reason="theoretical value; real machines reach less",
                hard_max=1.0,
            ),
        ),
        checks=(
            Check(
                "particle_heavier",
                "hard",
                "The particles must be denser than the liquid",
                lambda v: v["particle_density"] > v["fluid_density"],
                hint="Light droplets move inwards; that case is not covered.",
            ),
        ),
        outputs=(
            Output("sigma", "Theoretical settling area.", "m**2", "Σ"),
            Output("capacity", "Flow cleared of all particles of this size.", "m**3/h", "Q_max"),
            Output("gravity_velocity", "Settling velocity of the particle under gravity.", "m/s", "w"),
            Output("g_force", "Acceleration at the outer radius over gravity.", "1", "x_G"),
            Output("smallest_removed", "Smallest particle removed completely at the flow Q.", "um", "d_0"),
            Output("needed_sigma", "Theoretical settling area needed for the flow Q.", "m**2", "Σ_n"),
        ),
        formulas=(
            "ω = 2·π·N, x_G = ω²·r_2/g",
            "tubular: Σ = π·L·(r_2² − r_1²)·ω²/[g·ln(r_2/r_1)]",
            "disc_stack: Σ = 2·π·z·ω²·(r_2³ − r_1³)/(3·g·tan β)",
            "w = g·d²·(ρ_p − ρ)/(18·μ)",
            "Q_max = η_m·Σ·w, Σ_n = Q/(η_m·w)",
            "d_0 = √{18·μ·Q/[g·(ρ_p − ρ)·η_m·Σ]}",
        ),
        assumptions=(
            (
                "Stokes' law, plug flow through the bowl, liquid turning with the bowl; a particle is removed "
                "when it reaches the wall."
            ),
        ),
        limitations=(
            (
                "Some books use the particle of which half is removed; their capacity for the same sigma is about "
                "twice as large."
            ),
            ("Compare machines of the same type; between types the efficiencies differ."),
            ("The strength of the bowl limits speed and radius."),
        ),
        sources=(
            HOLDICH_CENTRIFUGE,
            DISC_STACK,
            MECHANICS,
        ),
        related=(
            "mechanical/S-6101",
            "mechanical/S-1001",
            "mechanical/S-6001",
        ),
        formula=_formula,
    )
)
