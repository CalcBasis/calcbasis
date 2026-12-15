"""mechanical/P-306 — smallest pipe bore for a flow and an allowable friction pressure drop."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from .p303_friction_factor import COLEBROOK, MOODY, RE_LAMINAR, RE_TURBULENT, colebrook
from .p304_darcy_weisbach import DARCY_WEISBACH, DENSITY, FLOW, FLOW_OUTPUTS, LENGTH, ROUGHNESS, VISCOSITY, warn_rough

CALC_ID = "mechanical/P-306"


def pressure_drop(d: float, q: float, length: float, rho: float, mu: float, eps: float) -> tuple[float, float, float]:
    """Friction pressure drop (Pa), Reynolds number and friction factor for bore d (m); Colebrook when not laminar."""
    vel = q / (math.pi / 4.0 * d**2)
    re = rho * vel * d / mu
    f = 64.0 / re if re < RE_LAMINAR else colebrook(re, eps / d)
    return f * length / d * 0.5 * rho * vel**2, re, f


def solve_diameter(q: float, length: float, dp: float, rho: float, mu: float, eps: float) -> float:
    """Bore (m) at which the friction pressure drop equals dp, by bisection (the drop falls steadily with bore)."""
    lo, hi = 1.0e-4, 1.0e-4
    while pressure_drop(hi, q, length, rho, mu, eps)[0] > dp:
        lo, hi = hi, hi * 2.0
    if hi == lo:
        return hi
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if pressure_drop(mid, q, length, rho, mu, eps)[0] > dp:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1.0e-13 * hi:
            break
    return hi


def _formula(v, ctx):
    q, rho, mu = v["volumetric_flow"] / 3600.0, v["density"], v["dynamic_viscosity"] * 1.0e-3
    eps = v["roughness"] * 1.0e-3
    d = solve_diameter(q, v["length"], v["allowable_pressure_drop"] * 1.0e3, rho, mu, eps)
    dp, re, f = pressure_drop(d, q, v["length"], rho, mu, eps)
    if RE_LAMINAR <= re <= RE_TURBULENT:
        ctx.warn(
            "critical_zone",
            f"At the bore found Re = {re:.0f}, in the critical zone between {RE_LAMINAR:.0f} and "
            f"{RE_TURBULENT:.0f}. The turbulent friction factor was used, which gives the larger bore.",
        )
    warn_rough(eps / d, ctx)
    ctx.warn(
        "exact_bore",
        "This is the exact bore that uses up the allowable pressure drop. Choose the next larger standard "
        "pipe (mechanical/P-101) and confirm with mechanical/P-304.",
    )
    return {
        "inside_diameter": d * 1.0e3,
        "velocity": q / (math.pi / 4.0 * d**2),
        "reynolds_number": re,
        "friction_factor": f,
        "relative_roughness": eps / d,
        "pressure_drop": dp * 1.0e-3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pipe diameter for a flow and allowable pressure drop",
        version="1.0.0",
        summary=(
            "Smallest inside diameter of a straight round pipe that passes a given flow within an allowable "
            "friction pressure drop. The Darcy-Weisbach equation with the Colebrook friction factor (64/Re when "
            "laminar) is solved for the bore by bisection. Returns the bore with the velocity, Reynolds number "
            "and friction factor at that bore; pick the next standard size above it."
        ),
        keywords=(
            "pipe sizing",
            "line sizing",
            "diameter for pressure drop",
            "minimum pipe diameter",
            "size a pipe",
            "管径计算",
            "管道选径",
            "按压降定管径",
        ),
        inputs=(
            FLOW,
            LENGTH,
            Param(
                "allowable_pressure_drop",
                "Friction pressure drop allowed over the length of straight pipe.",
                unit="kPa",
                symbol="Δp_allow",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DENSITY,
            VISCOSITY,
            ROUGHNESS,
        ),
        outputs=(
            Output("inside_diameter", "Smallest bore that keeps the pressure drop within the allowable.", "mm", "d"),
            *FLOW_OUTPUTS,
            Output(
                "pressure_drop", "Pressure drop at the bore found (equals the allowable).", "kPa", intermediate=True
            ),
        ),
        formulas=(
            "Δp(d) = f·(L/d)·ρ·v²/2, with v = 4·Q/(π·d²)",
            "f = 64/Re (Re < 2000), else 1/√f = −2·log10(ε/(3.7·d) + 2.51/(Re·√f))",
            "solve Δp(d) = Δp_allow for d",
        ),
        assumptions=(
            "Steady, fully developed, incompressible flow of a Newtonian fluid in a full round pipe.",
            "The allowable pressure drop is all friction in straight pipe; allow for fittings by adding their "
            "equivalent length to the length.",
            "The absolute roughness does not change with the size.",
        ),
        limitations=(
            "Velocity limits (erosion, noise, settling, static electricity) are not checked; compare the "
            "velocity returned with the limits for the service.",
            "The result is a bore, not a pipe size.",
            "Not for gases with a large pressure drop.",
        ),
        sources=(DARCY_WEISBACH, COLEBROOK, MOODY),
        related=("mechanical/P-304", "mechanical/P-305", "mechanical/P-101"),
        formula=_formula,
    )
)
