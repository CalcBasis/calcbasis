"""mechanical/P-431 — force of a liquid slug on a bend."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER
from .p423_homogeneous_two_phase import LIQUID_DENSITY

CALC_ID = "mechanical/P-431"

MOMENTUM = Source(
    title="Momentum balance for a liquid slug turning through a bend",
    license_status="own_derivation",
    note="A slug of density ρ moving at velocity v through a bore of area A carries a momentum flow ρ·A·v². "
    "Turning it through an angle θ needs a force with components ρ·A·v²·(1 − cos θ) along the inlet leg and "
    "ρ·A·v²·sin θ across it, a resultant of ρ·A·v²·√(2·(1 − cos θ)). Derived here from the steady momentum "
    "equation; gas momentum and the pressure difference across the slug are left out. The dynamic load factor "
    "of 2 is the upper bound for a suddenly applied load on an undamped elastic system.",
)


def _formula(v, ctx):
    rho = v["liquid_density"]
    area = math.pi / 4.0 * (v["inside_diameter"] * 1e-3) ** 2
    vel = v["slug_velocity"]
    theta = math.radians(v["bend_angle"])
    dlf = v["dynamic_load_factor"]
    momentum = rho * area * vel**2  # N
    resultant = momentum * math.sqrt(2.0 * (1.0 - math.cos(theta)))
    out = {
        "momentum_force": momentum / 1e3,
        "resultant_force": resultant / 1e3,
        "design_force": dlf * resultant / 1e3,
        "leg_force": dlf * momentum / 1e3,
    }
    if v["slug_length"] is not None:
        out["slug_duration"] = v["slug_length"] / vel
    if vel > 30.0:
        ctx.warn(
            "high_slug_velocity",
            f"A slug velocity of {vel:.1f} m/s is unusually high for a liquid slug; check that the mixture "
            "velocity, not the gas superficial velocity alone, was meant.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slug flow force on a bend",
        version="1.0.0",
        summary=(
            "Force of a liquid slug on a pipe bend from the momentum balance, F = ρ·A·v²·√(2·(1 − cos θ)), "
            "multiplied by a dynamic load factor. Gives the resultant on the bend, the force along one leg "
            "and, with the slug length, how long the load lasts."
        ),
        keywords=(
            "slug flow force",
            "slug force on elbow",
            "two-phase slug load",
            "liquid slug impact",
            "dynamic load factor",
            "段塞流冲击力",
            "液塞对弯头的作用力",
            "两相流动载荷",
        ),
        inputs=(
            LIQUID_DENSITY,
            DIAMETER,
            Param(
                "slug_velocity",
                "Velocity of the liquid slug. In steady slug flow it is close to the mixture velocity (gas plus "
                "liquid superficial velocity); a slug driven by a valve opening or a pig can be faster. No "
                "default.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_angle",
                "Angle through which the flow turns.",
                unit="deg",
                symbol="θ",
                default=90.0,
                default_reason="a 90° elbow is the usual case",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
            Param(
                "dynamic_load_factor",
                "Factor applied to the force for the dynamic response of the piping.",
                symbol="DLF",
                default=2.0,
                default_reason="upper bound for a suddenly applied load on an undamped elastic system; a lower "
                "value needs a dynamic analysis",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "slug_length",
                "Length of the liquid slug. Optional; gives the duration of the load.",
                unit="m",
                symbol="L_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_force", "Resultant force on the bend times the dynamic load factor.", "kN", "F_d"),
            Output(
                "leg_force",
                "Force along one leg (momentum flow times the dynamic load factor); the unbalanced axial load "
                "on a straight run between two bends while the slug is at one of them.",
                "kN",
                "F_leg",
            ),
            Output("resultant_force", "Static resultant on the bend.", "kN", "F_r", intermediate=True),
            Output("momentum_force", "Momentum flow of the slug, ρ·A·v².", "kN", "F_m", intermediate=True),
            Output("slug_duration", "Time the slug takes to pass the bend.", "s", "t_s"),
        ),
        formulas=(
            "F_m = ρ_l·A·v², A = π·d²/4",
            "F_r = F_m·√(2·(1 − cos θ))",
            "F_d = DLF·F_r, F_leg = DLF·F_m",
            "t_s = L_s/v",
        ),
        assumptions=(
            "The slug fills the whole bore and is all liquid; the gas between slugs has negligible momentum.",
            "The slug keeps its velocity through the bend.",
            "The force is applied suddenly; the dynamic load factor covers the response of the piping.",
        ),
        limitations=(
            "Does not predict whether slug flow occurs, nor the slug velocity, length or frequency; use a "
            "flow-regime method or a transient simulation for those.",
            "The pressure difference across the slug, which adds to the load on a leg when gas pressure drives "
            "the slug, is not included.",
            "If the slug frequency is near a natural frequency of the piping (mechanical/P-628) a dynamic "
            "analysis is needed; the factor of 2 does not cover resonance.",
            "Not for water hammer or steam condensation-induced hammer (mechanical/P-502, P-505).",
        ),
        sources=(MOMENTUM,),
        related=("mechanical/P-505", "mechanical/P-423", "mechanical/P-628"),
        formula=_formula,
    )
)
