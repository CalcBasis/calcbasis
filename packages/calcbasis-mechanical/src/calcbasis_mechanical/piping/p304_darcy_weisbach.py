"""mechanical/P-304 — Darcy-Weisbach pressure drop in a straight pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p303_friction_factor import COLEBROOK, METHOD_PARAM, MOODY, friction_factor

CALC_ID = "mechanical/P-304"
G = 9.80665

DARCY_WEISBACH = Source(
    title="Darcy-Weisbach equation for friction loss in pipe flow, h_f = f·(L/d)·v²/(2g)",
    license_status="public_domain",
    note="Nineteenth-century result (Weisbach 1845, Darcy 1857) given in every fluid mechanics text.",
)

DIAMETER = Param(
    "inside_diameter",
    "Inside diameter of the pipe (mechanical/P-101 gives it for a nominal size and schedule).",
    unit="mm",
    symbol="d",
    hard_min=0.0,
    hard_min_exclusive=True,
)
LENGTH = Param(
    "length",
    "Length of straight pipe.",
    unit="m",
    symbol="L",
    hard_min=0.0,
    hard_min_exclusive=True,
)
FLOW = Param(
    "volumetric_flow",
    "Volumetric flow rate at flowing conditions (mechanical/P-302 converts from mass flow or velocity).",
    unit="m**3/h",
    symbol="Q",
    hard_min=0.0,
    hard_min_exclusive=True,
)
DENSITY = Param(
    "density",
    "Fluid density at flowing conditions. No default: it must match the fluid and temperature "
    "(mechanical/P-122 for water).",
    unit="kg/m**3",
    symbol="ρ",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_min=400.0,
    soft_max=2000.0,
    range_reason="common liquids lie between about 400 and 2000 kg/m³; for a gas this incompressible "
    "calculation holds only while the pressure drop is a small fraction of the absolute pressure.",
)
VISCOSITY = Param(
    "dynamic_viscosity",
    "Dynamic viscosity at flowing conditions. No default (mechanical/P-122 for water).",
    unit="mPa*s",
    symbol="μ",
    hard_min=0.0,
    hard_min_exclusive=True,
)
ROUGHNESS = Param(
    "roughness",
    "Absolute roughness of the pipe wall. No default: it depends on material and condition "
    "(mechanical/P-106; new commercial steel is 0.046 mm). Use 0 for a smooth pipe.",
    unit="mm",
    symbol="ε",
    hard_min=0.0,
)


def straight_pipe(d_mm: float, q: float, rho: float, mu: float, eps_mm: float, method: str, ctx) -> dict:
    """Velocity, Reynolds number and friction factor for flow q (m³/s) in a pipe of bore d_mm."""
    d = d_mm * 1.0e-3
    vel = q / (math.pi / 4.0 * d**2)
    re = rho * vel * d / mu
    rr = eps_mm / d_mm
    return {
        "velocity": vel,
        "reynolds_number": re,
        "relative_roughness": rr,
        "friction_factor": friction_factor(re, rr, method, ctx),
    }


def warn_rough(rr: float, ctx) -> None:
    if rr > 0.05:
        ctx.warn(
            "beyond_moody_chart",
            f"Relative roughness ε/d = {rr:.3g} is above 0.05, the end of the Moody chart; the friction factor "
            "is an extrapolation.",
        )


def _formula(v, ctx):
    flow = straight_pipe(
        v["inside_diameter"],
        v["volumetric_flow"] / 3600.0,
        v["density"],
        v["dynamic_viscosity"] * 1.0e-3,
        v["roughness"],
        v["method"],
        ctx,
    )
    warn_rough(flow["relative_roughness"], ctx)
    d = v["inside_diameter"] * 1.0e-3
    dyn = 0.5 * v["density"] * flow["velocity"] ** 2
    dp = flow["friction_factor"] * v["length"] / d * dyn
    return {
        "pressure_drop": dp * 1.0e-3,
        "head_loss": dp / (v["density"] * G),
        "pressure_gradient": dp / v["length"],
        "dynamic_pressure": dyn,
        **flow,
    }


FLOW_OUTPUTS = (
    Output("velocity", "Mean velocity.", "m/s", "v"),
    Output("reynolds_number", "Reynolds number.", "1", "Re"),
    Output("friction_factor", "Darcy friction factor used.", "1", "f"),
    Output("relative_roughness", "ε/d.", "1", intermediate=True),
)

register(
    Calculation(
        id=CALC_ID,
        name="Darcy-Weisbach pressure drop in straight pipe",
        version="1.0.0",
        summary=(
            "Friction pressure drop and head loss of an incompressible fluid in a straight round pipe by the "
            "Darcy-Weisbach equation. The velocity, Reynolds number and Darcy friction factor (64/Re when "
            "laminar, Colebrook or a chosen explicit formula when turbulent) are worked out from the flow, "
            "bore, density, viscosity and wall roughness. Roughness, density and viscosity have no defaults."
        ),
        keywords=(
            "pressure drop",
            "pipe friction loss",
            "head loss",
            "Darcy-Weisbach",
            "line pressure drop",
            "friction pressure loss liquid",
            "压降",
            "沿程阻力",
            "摩擦损失",
            "水头损失",
            "达西公式",
        ),
        inputs=(DIAMETER, LENGTH, FLOW, DENSITY, VISCOSITY, ROUGHNESS, METHOD_PARAM),
        outputs=(
            Output("pressure_drop", "Friction pressure drop over the length.", "kPa", "Δp"),
            Output("head_loss", "Friction head loss in metres of the flowing fluid.", "m", "h_f"),
            *FLOW_OUTPUTS,
            Output("pressure_gradient", "Pressure drop per length.", "Pa/m", intermediate=True),
            Output("dynamic_pressure", "ρ·v²/2.", "Pa", intermediate=True),
        ),
        formulas=(
            "v = 4·Q/(π·d²)",
            "Re = ρ·v·d/μ",
            "f = 64/Re (Re < 2000), else from ε/d and Re by the chosen formula (mechanical/P-303)",
            "Δp = f·(L/d)·ρ·v²/2",
            "h_f = Δp/(ρ·g)",
        ),
        assumptions=(
            "Steady, fully developed, incompressible flow of a Newtonian fluid in a full round pipe of constant bore.",
            "Friction only: no fittings, no elevation change, no acceleration (mechanical/P-320 adds them).",
        ),
        limitations=(
            "For gases and vapours use it only while the pressure drop is under about 10 % of the inlet "
            "absolute pressure; otherwise a compressible method is needed.",
            "In the critical zone (Re 2000 to 4000) the result is uncertain and a warning is given.",
            "Roughness values are for the condition named; old or fouled pipe can lose several times more.",
        ),
        sources=(DARCY_WEISBACH, COLEBROOK, MOODY),
        related=("mechanical/P-303", "mechanical/P-305", "mechanical/P-306", "mechanical/P-320"),
        formula=_formula,
    )
)
