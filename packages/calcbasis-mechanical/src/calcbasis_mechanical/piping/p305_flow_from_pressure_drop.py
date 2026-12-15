"""mechanical/P-305 — flow rate in a straight pipe for a given friction pressure drop."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from .p303_friction_factor import COLEBROOK, MOODY, RE_LAMINAR, RE_TURBULENT
from .p304_darcy_weisbach import (
    DARCY_WEISBACH,
    DENSITY,
    DIAMETER,
    FLOW_OUTPUTS,
    LENGTH,
    ROUGHNESS,
    VISCOSITY,
    warn_rough,
)

CALC_ID = "mechanical/P-305"


def solve_flow(d_mm: float, length: float, dp: float, rho: float, mu: float, eps_mm: float, ctx) -> dict:
    """Velocity for a friction pressure drop dp (Pa), without iteration.

    Re·√f = (ρ·d/μ)·√(2·Δp·d/(ρ·L)) is known from the inputs, and the Colebrook equation gives 1/√f
    explicitly in terms of it.
    """
    d = d_mm * 1.0e-3
    rr = eps_mm / d_mm
    v_lam = dp * d**2 / (32.0 * mu * length)
    re_lam = rho * v_lam * d / mu
    if re_lam < RE_LAMINAR:
        vel, re = v_lam, re_lam
    else:
        root = math.sqrt(2.0 * dp * d / (rho * length))  # v·√f
        re_root_f = rho * d * root / mu
        vel = -2.0 * root * math.log10(rr / 3.7 + 2.51 / re_root_f)
        re = rho * vel * d / mu
        if re <= RE_TURBULENT:
            ctx.warn(
                "critical_zone",
                f"The turbulent solution has Re = {re:.0f}, in or below the critical zone ({RE_LAMINAR:.0f} to "
                f"{RE_TURBULENT:.0f}), while the laminar solution has Re = {re_lam:.0f}. The flow regime is "
                "uncertain here; the turbulent (lower) flow is returned.",
            )
    return {
        "velocity": vel,
        "reynolds_number": re,
        "relative_roughness": rr,
        "friction_factor": 2.0 * dp * d / (rho * length * vel**2),
    }


def _formula(v, ctx):
    flow = solve_flow(
        v["inside_diameter"],
        v["length"],
        v["pressure_drop"] * 1.0e3,
        v["density"],
        v["dynamic_viscosity"] * 1.0e-3,
        v["roughness"],
        ctx,
    )
    warn_rough(flow["relative_roughness"], ctx)
    q = flow["velocity"] * math.pi / 4.0 * (v["inside_diameter"] * 1.0e-3) ** 2
    return {"volumetric_flow": q * 3600.0, "mass_flow": q * v["density"], **flow}


register(
    Calculation(
        id=CALC_ID,
        name="Flow rate for a given pressure drop in straight pipe",
        version="1.0.0",
        summary=(
            "Flow rate that a given friction pressure drop drives through a straight round pipe. The "
            "Darcy-Weisbach and Colebrook equations are solved directly, without trial and error, because "
            "Re·√f is known from the pressure drop; laminar flow uses the Hagen-Poiseuille law. Returns the "
            "volumetric and mass flow, velocity, Reynolds number and friction factor."
        ),
        keywords=(
            "flow from pressure drop",
            "pipe capacity",
            "flow rate available head",
            "Colebrook explicit flow",
            "Hagen-Poiseuille",
            "已知压降求流量",
            "管道通过能力",
            "流量计算",
        ),
        inputs=(
            DIAMETER,
            LENGTH,
            Param(
                "pressure_drop",
                "Friction pressure drop available over the length (after subtracting static head and fitting losses).",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DENSITY,
            VISCOSITY,
            ROUGHNESS,
        ),
        outputs=(
            Output("volumetric_flow", "Volumetric flow rate.", "m**3/h", "Q"),
            Output("mass_flow", "Mass flow rate.", "kg/s", "ṁ"),
            *FLOW_OUTPUTS,
        ),
        formulas=(
            "v = Δp·d²/(32·μ·L)  (laminar, when this gives Re < 2000)",
            "v·√f = √(2·Δp·d/(ρ·L))",
            "v = −2·√(2·Δp·d/(ρ·L))·log10(ε/(3.7·d) + 2.51·μ/(ρ·d·√(2·Δp·d/(ρ·L))))  (turbulent)",
            "Q = v·π·d²/4",
        ),
        assumptions=(
            "Steady, fully developed, incompressible flow of a Newtonian fluid in a full round pipe.",
            "The whole pressure drop given is friction in straight pipe.",
            "Turbulent friction by the Colebrook equation.",
        ),
        limitations=(
            "Fitting losses and elevation are not included; with them the flow has to be found by repeating "
            "mechanical/P-320.",
            "Near the critical zone two solutions can exist; a warning is given and the lower flow returned.",
            "Not for gases with a large pressure drop.",
        ),
        sources=(DARCY_WEISBACH, COLEBROOK, MOODY),
        related=("mechanical/P-304", "mechanical/P-306", "mechanical/P-303"),
        formula=_formula,
    )
)
