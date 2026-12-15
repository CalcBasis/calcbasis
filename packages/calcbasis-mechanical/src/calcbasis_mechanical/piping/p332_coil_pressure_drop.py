"""mechanical/P-332 — friction pressure drop in a helical coil or curved pipe."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p303_friction_factor import COLEBROOK, METHOD_PARAM, TURBULENT, churchill
from .p304_darcy_weisbach import DENSITY, DIAMETER, FLOW, LENGTH, ROUGHNESS, VISCOSITY, warn_rough

CALC_ID = "mechanical/P-332"
G = 9.80665

SCHMIDT = Source(
    title="Schmidt (1967) friction factor and transition Reynolds number for helical coils",
    license_status="method_cited",
    note="Transition Re_c = 2300·(1 + 8.6·(d/D_c)^0.45). Laminar: f = (64/Re)·(1 + 0.14·(d/D_c)^0.97·Re^m) with "
    "m = 1 − 0.644·(d/D_c)^0.312. Turbulent: f = f_s·(1 + (28800/Re)·(d/D_c)^0.62) below Re = 22000 and "
    "f = f_s·(1 + 0.0823·(1 + d/D_c)·(d/D_c)^0.53·Re^0.25) above, where f_s is the straight-pipe friction "
    "factor. Schmidt, Chemie Ingenieur Technik 39 (1967). The paper was not read; the expressions are those "
    "of the open-source fluids library (MIT licence), functions helical_transition_Re_Schmidt, "
    "helical_laminar_fd_Schmidt and helical_turbulent_fd_Schmidt, and results were compared with it. The "
    "validity range quoted there is 100 < Re < 150000.",
    url="https://fluids.readthedocs.io/fluids.friction.html",
)
DEAN = Source(
    title="Dean number",
    license_status="public_domain",
    note="De = Re·√(d/D_c), the similarity parameter of laminar flow in curved pipes (Dean, 1927). Reported "
    "for reference; the Schmidt formulas use Re and d/D_c separately.",
)


def critical_reynolds(ratio: float) -> float:
    return 2300.0 * (1.0 + 8.6 * ratio**0.45)


def coil_friction(re: float, ratio: float, rr: float, method: str) -> tuple[float, float, bool]:
    """Return (coil friction factor, straight friction factor, turbulent?) by Schmidt's formulas."""
    turbulent = re >= critical_reynolds(ratio)
    if not turbulent:
        straight = 64.0 / re
        return straight * (1.0 + 0.14 * ratio**0.97 * re ** (1.0 - 0.644 * ratio**0.312)), straight, False
    straight = churchill(re, rr) if method == "churchill" else TURBULENT[method](re, rr)
    if re < 2.2e4:
        factor = 1.0 + 2.88e4 / re * ratio**0.62
    else:
        factor = 1.0 + 0.0823 * (1.0 + ratio) * ratio**0.53 * re**0.25
    return straight * factor, straight, True


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    dc = v["coil_diameter"] * 1e-3
    if dc <= d:
        raise CalcError(
            "invalid_value",
            "The coil diameter (centreline to centreline) must be larger than the tube bore.",
            hint="coil_diameter is the mean diameter of the helix, not the tube diameter.",
        )
    ratio = d / dc
    rr = v["roughness"] / v["inside_diameter"]
    rho, mu = v["density"], v["dynamic_viscosity"] * 1e-3
    vel = v["volumetric_flow"] / 3600.0 / (math.pi / 4.0 * d**2)
    re = rho * vel * d / mu
    warn_rough(rr, ctx)
    f_coil, f_straight, turbulent = coil_friction(re, ratio, rr, v["method"])
    dp = f_coil * v["length"] / d * 0.5 * rho * vel**2
    if re < 100.0 or re > 1.5e5:
        ctx.warn(
            "outside_correlation_range",
            f"Re = {re:.3g} is outside 100 to 150000, the range quoted for Schmidt's coil formulas.",
        )
    if ratio > 0.14:
        ctx.warn(
            "tight_coil",
            f"d/D_c = {ratio:.3f} is above 0.14, beyond which the transition formula is not recommended; the "
            "result for such a tight coil is an extrapolation.",
        )
    return {
        "pressure_drop": dp / 1e3,
        "head_loss": dp / (rho * G),
        "friction_factor": f_coil,
        "straight_friction_factor": f_straight,
        "curvature_factor": f_coil / f_straight,
        "critical_reynolds_number": critical_reynolds(ratio),
        "reynolds_number": re,
        "dean_number": re * math.sqrt(ratio),
        "velocity": vel,
        "turbulent": 1.0 if turbulent else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Coil and curved pipe pressure drop",
        version="1.0.0",
        summary=(
            "Friction pressure drop of single-phase flow in a helical coil or long curved pipe by Schmidt's "
            "formulas: the secondary flow raises the friction factor above the straight-pipe value and delays "
            "the transition to turbulence to Re_c = 2300·(1 + 8.6·(d/D_c)^0.45). Gives the pressure drop, the "
            "coil friction factor, its ratio to the straight-pipe value and the Dean number."
        ),
        keywords=(
            "helical coil pressure drop",
            "curved pipe friction factor",
            "Dean number",
            "coiled tube",
            "Schmidt correlation",
            "盘管压降",
            "螺旋管摩擦系数",
            "迪恩数",
        ),
        inputs=(
            DIAMETER,
            Param(
                "coil_diameter",
                "Mean diameter of the helix, measured between tube centrelines.",
                unit="mm",
                symbol="D_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                LENGTH.name,
                "Developed length of the coiled tube (per turn: √((π·D_c)² + pitch²)).",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            FLOW,
            DENSITY,
            VISCOSITY,
            ROUGHNESS,
            METHOD_PARAM,
        ),
        outputs=(
            Output("pressure_drop", "Friction pressure drop over the coiled length.", "kPa", "Δp_f"),
            Output("head_loss", "Pressure drop as head of the flowing fluid.", "m", "h_f"),
            Output("friction_factor", "Darcy friction factor of the coil.", "1", "f_c"),
            Output("curvature_factor", "Coil friction factor over the straight-pipe value.", "1", "f_c/f_s"),
            Output("straight_friction_factor", "Friction factor of a straight pipe at the same Re.", "1", "f_s"),
            Output("critical_reynolds_number", "Reynolds number of transition in the coil.", "1", "Re_c"),
            Output("reynolds_number", "Reynolds number on the tube bore.", "1", "Re"),
            Output("dean_number", "De = Re·√(d/D_c).", "1", "De", intermediate=True),
            Output("velocity", "Mean velocity.", "m/s", "v", intermediate=True),
            Output("turbulent", "1 if the turbulent formula was used, 0 for laminar.", "1", intermediate=True),
        ),
        formulas=(
            "Re_c = 2300·(1 + 8.6·(d/D_c)^0.45)",
            "f_c = (64/Re)·(1 + 0.14·(d/D_c)^0.97·Re^(1 − 0.644·(d/D_c)^0.312)) for Re < Re_c",
            "f_c = f_s·(1 + (28800/Re)·(d/D_c)^0.62) for Re_c ≤ Re < 22000",
            "f_c = f_s·(1 + 0.0823·(1 + d/D_c)·(d/D_c)^0.53·Re^0.25) for Re ≥ 22000",
            "Δp_f = f_c·(L/d)·ρ·v²/2, De = Re·√(d/D_c)",
        ),
        assumptions=(
            "Fully developed single-phase incompressible flow; constant properties.",
            "The pitch is small against the coil diameter, so the curvature is that of a circle of diameter D_c.",
            "In turbulent flow the straight-pipe friction factor carries the wall roughness; Schmidt's factor "
            "multiplies it.",
        ),
        limitations=(
            "The friction factor jumps at Re_c between the laminar and turbulent formulas; near the "
            "transition the result is uncertain.",
            "Quoted range 100 < Re < 150000; the transition formula is recommended for d/D_c below 0.14.",
            "Entrance and exit losses, elevation and the straight leads to the coil are not included.",
            "A single bend or elbow is a fitting, not a coil: use mechanical/P-309 or P-312.",
        ),
        sources=(SCHMIDT, DEAN, COLEBROOK),
        related=("mechanical/P-304", "mechanical/P-303", "mechanical/P-312"),
        formula=_formula,
    )
)
