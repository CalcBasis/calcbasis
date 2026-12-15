"""mechanical/P-326 — pressure drop of a Bingham plastic (yield-stress liquid or slurry) in a pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY, DIAMETER, FLOW, LENGTH

CALC_ID = "mechanical/P-326"

BUCKINGHAM_REINER = Source(
    title="Laminar pipe flow of a Bingham plastic (Buckingham, 1921; Reiner)",
    license_status="public_domain",
    note="Integrating τ = τ₀ + μ_p·γ̇ over the pipe section gives 8v/d = (τ_w/μ_p)·(1 − 4ξ/3 + ξ⁴/3) with "
    "ξ = τ₀/τ_w, which in friction factor form is f_L = (64/Re)·[1 + He/(6·Re) − (64/3)·He⁴/(f_L³·Re⁷)] (Darcy). "
    "E. Buckingham, ASTM Proceedings 21 (1921) 1154. The paper was not read; the dimensionless form was "
    "checked against the Wikipedia article 'Bingham plastic' on 2026-12-15, and the wall-stress form used "
    "in the code is equivalent to it.",
    url="https://en.wikipedia.org/wiki/Bingham_plastic",
)
DARBY_MELSON = Source(
    title="Friction factor of Bingham plastics in all flow regimes (Darby and Melson, 1981; Darby et al., 1992)",
    license_status="method_cited",
    note="Turbulent Fanning factor f_T = 10^a·Re^−0.193 with a = −1.47·[1 + 0.146·exp(−2.9 x 10⁻⁵·He)], combined "
    "with the laminar factor as f = (f_L^m + f_T^m)^(1/m), m = 1.7 + 40 000/Re. R. Darby and J. Melson, "
    "Chemical Engineering 88 (28 Dec 1981) 59; constants as refined by Darby et al., Chemical Engineering, "
    "September 1992. Neither article was read; the equations and constants were checked against the "
    "Wikipedia article 'Bingham plastic' on 2026-12-15, which cites both.",
    url="https://en.wikipedia.org/wiki/Bingham_plastic",
)


def laminar_wall_stress(velocity: float, diameter: float, viscosity: float, yield_stress: float) -> float:
    """Wall shear stress in laminar flow from the Buckingham equation, by bisection."""
    target = 8.0 * velocity / diameter

    def rate(tau_w: float) -> float:
        xi = yield_stress / tau_w
        return tau_w / viscosity * (1.0 - 4.0 * xi / 3.0 + xi**4 / 3.0)

    lo = yield_stress
    hi = max(yield_stress, viscosity * target) * 2.0 + 1e-12
    while rate(hi) < target:
        hi *= 2.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if rate(mid) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def turbulent_darcy(reynolds: float, hedstrom: float) -> float:
    a = -1.47 * (1.0 + 0.146 * math.exp(-2.9e-5 * hedstrom))
    return 4.0 * 10.0**a * reynolds**-0.193


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    rho = v["density"]
    mu = v["plastic_viscosity"] * 1e-3
    tau0 = v["yield_stress"]
    velocity = v["volumetric_flow"] / 3600.0 / (math.pi / 4.0 * d**2)
    reynolds = rho * velocity * d / mu
    hedstrom = rho * d**2 * tau0 / mu**2
    tau_w_lam = laminar_wall_stress(velocity, d, mu, tau0)
    f_lam = 8.0 * tau_w_lam / (rho * velocity**2)
    f_turb = turbulent_darcy(reynolds, hedstrom)
    m = 1.7 + 40000.0 / reynolds
    # Combine in logarithms: f_lam**m overflows for small Reynolds numbers.
    big, small = max(f_lam, f_turb), min(f_lam, f_turb)
    friction = big * (1.0 + (small / big) ** m) ** (1.0 / m)
    dp = friction * v["length"] / d * rho * velocity**2 / 2.0
    start = 4.0 * tau0 * v["length"] / d
    if f_turb > f_lam:
        ctx.warn(
            "turbulent_correlation",
            "The turbulent term governs. It is an empirical fit for slurries in smooth pipe, with a scatter of "
            "roughly ±20 %; settling slurries are not covered (see the limitations).",
        )
    return {
        "pressure_drop": dp / 1e3,
        "reynolds_number": reynolds,
        "hedstrom_number": hedstrom,
        "friction_factor": friction,
        "laminar_friction_factor": f_lam,
        "turbulent_friction_factor": f_turb,
        "velocity": velocity,
        "start_up_pressure": start / 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bingham plastic pressure drop",
        version="1.0.0",
        summary=(
            "Friction pressure drop of a Bingham plastic, τ = τ₀ + μ_p·γ̇, in a straight round pipe: the exact "
            "Buckingham-Reiner solution in laminar flow, the Darby-Melson turbulent factor, and their combined "
            "equation for all regimes. Also gives the pressure needed to start flow against the yield stress, "
            "Δp₀ = 4·τ₀·L/d."
        ),
        keywords=(
            "Bingham plastic pressure drop",
            "yield stress fluid pipe flow",
            "Hedstrom number",
            "Buckingham-Reiner equation",
            "non-settling slurry pressure drop",
            "宾汉流体压降",
            "屈服应力",
            "浆体管道",
        ),
        inputs=(
            FLOW,
            DIAMETER,
            LENGTH,
            DENSITY,
            Param(
                "plastic_viscosity",
                "Plastic viscosity μ_p: slope of shear stress against shear rate above the yield stress, "
                "fitted over the shear rates in the pipe. No default.",
                unit="mPa*s",
                symbol="μ_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_stress",
                "Yield stress τ₀ of the Bingham model; 0 gives a Newtonian liquid. No default.",
                unit="Pa",
                symbol="τ_0",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("pressure_drop", "Friction pressure drop over the length.", "kPa", "Δp_f"),
            Output("reynolds_number", "Reynolds number on the plastic viscosity.", "1", "Re"),
            Output("hedstrom_number", "Hedstrom number.", "1", "He"),
            Output("friction_factor", "Darcy friction factor, combined equation.", "1", "f"),
            Output("start_up_pressure", "Pressure difference needed to start flow over the length.", "kPa", "Δp_0"),
            Output("laminar_friction_factor", "Laminar Darcy factor.", "1", "f_L", intermediate=True),
            Output("turbulent_friction_factor", "Turbulent Darcy factor.", "1", "f_T", intermediate=True),
            Output("velocity", "Mean velocity.", "m/s", "v", intermediate=True),
        ),
        formulas=(
            "Re = ρ·v·d/μ_p, He = ρ·d²·τ₀/μ_p²",
            "8·v/d = (τ_w/μ_p)·(1 − 4ξ/3 + ξ⁴/3), ξ = τ₀/τ_w, f_L = 8·τ_w/(ρ·v²)",
            "f_T = 4·10^a·Re^−0.193, a = −1.47·[1 + 0.146·exp(−2.9×10⁻⁵·He)]",
            "f = (f_L^m + f_T^m)^(1/m), m = 1.7 + 40000/Re",
            "Δp_f = f·(L/d)·ρ·v²/2",
            "Δp_0 = 4·τ₀·L/d",
        ),
        assumptions=(
            "The liquid follows the Bingham model with constant τ₀ and μ_p; no time dependence.",
            "Homogeneous, non-settling suspension.",
            "Fully developed isothermal flow; wall roughness has no effect.",
        ),
        limitations=(
            "Settling slurries need a deposition velocity check and a heterogeneous flow model.",
            "With τ₀ = 0 the turbulent term is close to, but not the same as, the smooth-pipe "
            "Newtonian friction factor; use mechanical/P-304 for Newtonian liquids.",
            "Thixotropic materials (gelled crude, some muds) need a higher start-up pressure than Δp₀ from "
            "the flowing yield stress.",
            "Fittings are not included.",
        ),
        sources=(BUCKINGHAM_REINER, DARBY_MELSON),
        related=("mechanical/P-325", "mechanical/P-304", "mechanical/P-301"),
        formula=_formula,
    )
)
