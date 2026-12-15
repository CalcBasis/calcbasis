"""mechanical/P-325 — pressure drop of a power-law (non-Newtonian) liquid in a smooth pipe."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY, DIAMETER, FLOW, LENGTH

CALC_ID = "mechanical/P-325"

METZNER_REED = Source(
    title="Generalized Reynolds number for time-independent non-Newtonian liquids (Metzner and Reed, 1955)",
    license_status="method_cited",
    note="Re_MR = ρ·v^(2−n)·d^n / (K·8^(n−1)·((3n+1)/(4n))^n), defined so that laminar flow of a power-law liquid "
    "follows f = 64/Re_MR (Darcy) exactly; this is the Rabinowitsch-Mooney solution for τ = K·γ̇ⁿ. "
    "A. B. Metzner and J. C. Reed, AIChE Journal 1 (1955) 434. The paper was not read; the laminar result is "
    "re-derived in the hand calculations.",
)
DODGE_METZNER = Source(
    title="Turbulent friction factor of power-law liquids in smooth pipes (Dodge and Metzner, 1959)",
    license_status="method_cited",
    note="1/√f_F = (4/n^0.75)·log10(Re_MR·f_F^(1−n/2)) − 0.4/n^1.2 with the Fanning factor f_F = f/4. For n = 1 "
    "it is the Nikuradse-von Kármán smooth pipe law. D. W. Dodge and A. B. Metzner, AIChE Journal 5 (1959) "
    "189. The paper was not read; the equation was checked against the form quoted in K. T. Trinh, 'A general "
    "correlation for turbulent friction factors in non-Newtonian fluids' (arXiv 1009.0968, 2010). The data "
    "behind it cover n from about 0.36 to 1.0.",
    url="https://arxiv.org/abs/1009.0968",
)
RYAN_JOHNSON = Source(
    title="Laminar-turbulent transition of power-law liquids (Ryan and Johnson, 1959)",
    license_status="method_cited",
    note="Re_c = 6464·n / ((1+3n)²·(1/(2+n))^((2+n)/(1+n))), which gives 2100 for n = 1. N. W. Ryan and "
    "M. M. Johnson, AIChE Journal 5 (1959) 433. Written from memory of the formula as given in standard "
    "texts; neither the paper nor a text quoting the formula was consulted. It is consistent with their "
    "stability parameter Z_c = 808 (6464 = 8 x 808).",
)

CONSISTENCY = Param(
    "consistency_index",
    "Consistency index K of the power law τ = K·γ̇ⁿ, fitted to viscometer data over the shear rates in the "
    "pipe. Its true unit is Pa·sⁿ; enter that number with the unit Pa*s. No default.",
    unit="Pa*s",
    symbol="K",
    hard_min=0.0,
    hard_min_exclusive=True,
)
BEHAVIOUR_INDEX = Param(
    "flow_behaviour_index",
    "Flow behaviour index n of the power law: below 1 for shear-thinning liquids, 1 for Newtonian, above 1 for "
    "shear-thickening. No default.",
    symbol="n",
    hard_min=0.1,
    hard_max=1.5,
    soft_min=0.36,
    soft_max=1.0,
    range_reason="the turbulent correlation rests on data for n from about 0.36 to 1.0.",
)


def generalized_reynolds(density: float, velocity: float, diameter: float, k: float, n: float) -> float:
    return density * velocity ** (2.0 - n) * diameter**n / (k * 8.0 ** (n - 1.0) * ((3.0 * n + 1.0) / (4.0 * n)) ** n)


def critical_reynolds(n: float) -> float:
    return 6464.0 * n / ((1.0 + 3.0 * n) ** 2 * (1.0 / (2.0 + n)) ** ((2.0 + n) / (1.0 + n)))


def dodge_metzner_fanning(reynolds: float, n: float) -> float:
    """Fanning friction factor from the Dodge-Metzner equation, by bisection."""

    def residual(f: float) -> float:
        return 1.0 / math.sqrt(f) - (4.0 / n**0.75) * math.log10(reynolds * f ** (1.0 - n / 2.0)) + 0.4 / n**1.2

    lo, hi = 1e-7, 1.0
    if residual(lo) < 0.0 or residual(hi) > 0.0:
        raise CalcError(
            "out_of_scope",
            "The turbulent friction equation has no solution for this Reynolds number and n.",
            hint="Check the consistency index, its unit (Pa·sⁿ) and the flow behaviour index.",
        )
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if residual(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    q = v["volumetric_flow"] / 3600.0
    rho = v["density"]
    k = v["consistency_index"]
    n = v["flow_behaviour_index"]
    velocity = q / (math.pi / 4.0 * d**2)
    reynolds = generalized_reynolds(rho, velocity, d, k, n)
    re_c = critical_reynolds(n)
    if reynolds <= re_c:
        friction = 64.0 / reynolds
    else:
        friction = 4.0 * dodge_metzner_fanning(reynolds, n)
        if reynolds < 4000.0:
            ctx.warn(
                "transitional_flow",
                f"Re_MR = {reynolds:.0f} is just above the transition value {re_c:.0f}. The turbulent equation is "
                f"used, which gives the higher pressure drop; the laminar value would be f = {64.0 / reynolds:.4f}.",
            )
        ctx.warn(
            "smooth_pipe_only",
            "The turbulent friction factor is for a hydraulically smooth pipe. Wall roughness raises it, and "
            "drag-reducing (viscoelastic) liquids lower it; neither is covered.",
        )
    apparent_shear_rate = 8.0 * velocity / d
    wall_shear_rate = apparent_shear_rate * (3.0 * n + 1.0) / (4.0 * n)
    dp = friction * v["length"] / d * rho * velocity**2 / 2.0
    return {
        "pressure_drop": dp / 1e3,
        "generalized_reynolds_number": reynolds,
        "critical_reynolds_number": re_c,
        "friction_factor": friction,
        "velocity": velocity,
        "wall_shear_rate": wall_shear_rate,
        "apparent_viscosity": k * wall_shear_rate ** (n - 1.0) * 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Power-law liquid pressure drop",
        version="1.0.0",
        summary=(
            "Friction pressure drop of a power-law (shear-thinning or shear-thickening) liquid, τ = K·γ̇ⁿ, in a "
            "straight round pipe. Uses the Metzner-Reed generalized Reynolds number, f = 64/Re_MR in laminar "
            "flow, the Ryan-Johnson transition value and the Dodge-Metzner smooth-pipe equation in turbulent flow."
        ),
        keywords=(
            "power law fluid pressure drop",
            "non-Newtonian pipe flow",
            "Metzner-Reed Reynolds number",
            "Dodge-Metzner friction factor",
            "shear thinning pseudoplastic",
            "幂律流体压降",
            "非牛顿流体",
            "广义雷诺数",
        ),
        inputs=(FLOW, DIAMETER, LENGTH, DENSITY, CONSISTENCY, BEHAVIOUR_INDEX),
        outputs=(
            Output("pressure_drop", "Friction pressure drop over the length.", "kPa", "Δp_f"),
            Output("generalized_reynolds_number", "Metzner-Reed Reynolds number.", "1", "Re_MR"),
            Output("critical_reynolds_number", "Value of Re_MR at which laminar flow ends.", "1", "Re_c"),
            Output("friction_factor", "Darcy friction factor.", "1", "f"),
            Output("velocity", "Mean velocity.", "m/s", "v", intermediate=True),
            Output("wall_shear_rate", "Shear rate at the wall in laminar flow.", "1/s", "γ̇_w", intermediate=True),
            Output(
                "apparent_viscosity",
                "Apparent viscosity at the laminar wall shear rate.",
                "mPa*s",
                "μ_a",
                intermediate=True,
            ),
        ),
        formulas=(
            "Re_MR = ρ·v^(2−n)·d^n / (K·8^(n−1)·((3n+1)/(4n))^n)",
            "Re_c = 6464·n / ((1+3n)²·(1/(2+n))^((2+n)/(1+n)))",
            "f = 64/Re_MR for Re_MR ≤ Re_c",
            "1/√(f/4) = (4/n^0.75)·log10(Re_MR·(f/4)^(1−n/2)) − 0.4/n^1.2 for Re_MR > Re_c",
            "Δp_f = f·(L/d)·ρ·v²/2",
            "γ̇_w = (8·v/d)·(3n+1)/(4n), μ_a = K·γ̇_w^(n−1)",
        ),
        assumptions=(
            "The liquid follows the power law with constant K and n over the shear rates in the pipe.",
            "No yield stress, no time dependence and no elastic effects.",
            "Fully developed isothermal flow in a smooth round pipe.",
        ),
        limitations=(
            "K and n fitted at viscometer shear rates far from the wall shear rate reported here give a wrong "
            "pressure drop; refit over the right range.",
            "Liquids with a yield stress (pastes, many slurries) need a Bingham or Herschel-Bulkley model.",
            "Turbulent flow in rough pipe and drag-reducing polymer solutions are not covered.",
            "Fittings are not included; their loss coefficients in laminar non-Newtonian flow are much larger "
            "than the turbulent Newtonian values.",
        ),
        sources=(METZNER_REED, DODGE_METZNER, RYAN_JOHNSON),
        related=("mechanical/P-304", "mechanical/P-301", "mechanical/P-303"),
        formula=_formula,
    )
)
