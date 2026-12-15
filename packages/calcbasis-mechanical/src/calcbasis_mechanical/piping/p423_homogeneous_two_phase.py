"""mechanical/P-423 — two-phase gas-liquid pressure drop with the homogeneous model."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p303_friction_factor import COLEBROOK, METHOD_PARAM, friction_factor
from .p304_darcy_weisbach import DIAMETER, LENGTH, ROUGHNESS, warn_rough

CALC_ID = "mechanical/P-423"
G0 = 9.80665

HOMOGENEOUS = Source(
    title="Homogeneous (no-slip) model of two-phase flow",
    license_status="method_cited",
    note="Both phases move at one velocity and are treated as a single fluid of density "
    "1/ρ_h = x/ρ_g + (1 − x)/ρ_l. Mixture viscosity rules: McAdams et al. (1942), "
    "1/μ_h = x/μ_g + (1 − x)/μ_l; Cicchitti et al. (1960), μ_h = x·μ_g + (1 − x)·μ_l; Dukler et al. (1964), "
    "μ_h = ρ_h·(x·μ_g/ρ_g + (1 − x)·μ_l/ρ_l). Given in two-phase flow texts (Collier and Thome; Whalley). "
    "The original papers were not consulted.",
)

MASS_FLOW = Param(
    "mass_flow",
    "Total mass flow of gas plus liquid.",
    unit="kg/s",
    symbol="ṁ",
    hard_min=0.0,
    hard_min_exclusive=True,
)
LIQUID_DENSITY = Param(
    "liquid_density",
    "Density of the liquid phase at line conditions. No default.",
    unit="kg/m**3",
    symbol="ρ_l",
    hard_min=0.0,
    hard_min_exclusive=True,
)
GAS_DENSITY = Param(
    "gas_density",
    "Density of the gas or vapour phase at line pressure and temperature (mechanical/P-401). No default.",
    unit="kg/m**3",
    symbol="ρ_g",
    hard_min=0.0,
    hard_min_exclusive=True,
)
LIQUID_VISCOSITY = Param(
    "liquid_viscosity",
    "Dynamic viscosity of the liquid phase. No default.",
    unit="mPa*s",
    symbol="μ_l",
    hard_min=0.0,
    hard_min_exclusive=True,
)
GAS_VISCOSITY = Param(
    "gas_viscosity",
    "Dynamic viscosity of the gas or vapour phase. No default.",
    unit="mPa*s",
    symbol="μ_g",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def mixture_viscosity(model: str, x: float, rho_l: float, rho_g: float, mu_l: float, mu_g: float) -> float:
    if model == "mcadams":
        return 1.0 / (x / mu_g + (1.0 - x) / mu_l)
    if model == "cicchitti":
        return x * mu_g + (1.0 - x) * mu_l
    rho_h = 1.0 / (x / rho_g + (1.0 - x) / rho_l)
    return rho_h * (x * mu_g / rho_g + (1.0 - x) * mu_l / rho_l)


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    rr = v["roughness"] / v["inside_diameter"]
    x = v["quality"]
    rho_l, rho_g = v["liquid_density"], v["gas_density"]
    mu_l, mu_g = v["liquid_viscosity"] * 1e-3, v["gas_viscosity"] * 1e-3
    flux = v["mass_flow"] / (math.pi / 4.0 * d**2)
    rho_h = 1.0 / (x / rho_g + (1.0 - x) / rho_l)
    mu_h = mixture_viscosity(v["viscosity_model"], x, rho_l, rho_g, mu_l, mu_g)
    re = flux * d / mu_h
    f = friction_factor(re, rr, v["method"], ctx)
    warn_rough(rr, ctx)
    friction = f * v["length"] / d * flux**2 / (2.0 * rho_h)
    static = rho_h * G0 * v["elevation_change"]
    void = (x / rho_g) * rho_h
    if rho_g >= rho_l:
        ctx.warn(
            "gas_denser_than_liquid",
            f"The gas density ({rho_g:g} kg/m³) is not below the liquid density ({rho_l:g} kg/m³); check that "
            "the two were not swapped.",
        )
    elif 0.0 < x < 1.0 and flux < 2000.0 and rho_l / rho_g > 10.0:
        ctx.warn(
            "slip_likely",
            f"Mass flux {flux:.0f} kg/(m²·s) with a density ratio of {rho_l / rho_g:.0f}: as a rule of thumb the "
            "homogeneous model is reliable at mass fluxes above about 2000 kg/(m²·s) or density ratios below "
            "about 10. Here the phases are likely to slip (stratified, slug or annular flow) and the result can "
            "be well off; compare with mechanical/P-424.",
        )
    return {
        "pressure_drop": (friction + static) / 1e3,
        "friction_pressure_drop": friction / 1e3,
        "static_pressure_change": static / 1e3,
        "mixture_density": rho_h,
        "mixture_velocity": flux / rho_h,
        "void_fraction": void,
        "mixture_viscosity": mu_h * 1e3,
        "mass_flux": flux,
        "reynolds_number": re,
        "friction_factor": f,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Two-phase pressure drop: homogeneous model",
        version="1.0.0",
        summary=(
            "Pressure drop of a gas-liquid mixture in a pipe, treating it as one fluid with the no-slip density "
            "1/ρ_h = x/ρ_g + (1 − x)/ρ_l and a mixture viscosity (McAdams, Cicchitti or Dukler): friction by "
            "Darcy-Weisbach, Δp_f = f·(L/d)·G²/(2·ρ_h), plus the static head ρ_h·g·Δz. Suited to well-mixed flow "
            "at high mass flux or high pressure; a warning is given when slip between the phases is likely."
        ),
        keywords=(
            "two-phase pressure drop",
            "homogeneous model",
            "gas liquid flow pipe",
            "flashing condensate line",
            "McAdams viscosity",
            "no-slip density",
            "两相流压降",
            "均相模型",
        ),
        inputs=(
            DIAMETER,
            LENGTH,
            ROUGHNESS,
            MASS_FLOW,
            Param(
                "quality",
                "Mass fraction of gas or vapour in the total flow (0 = all liquid, 1 = all gas).",
                symbol="x",
                hard_min=0.0,
                hard_max=1.0,
            ),
            LIQUID_DENSITY,
            GAS_DENSITY,
            LIQUID_VISCOSITY,
            GAS_VISCOSITY,
            Param(
                "elevation_change",
                "Rise of the outlet above the inlet (negative for downward flow).",
                unit="m",
                symbol="Δz",
                default=0.0,
                default_reason="horizontal line",
            ),
            Param(
                "viscosity_model",
                "Mixture viscosity rule: mcadams, cicchitti or dukler.",
                kind="choice",
                choices=("mcadams", "cicchitti", "dukler"),
                default="mcadams",
                default_reason="the McAdams rule is the most common choice with the homogeneous model; the "
                "three rules change the friction factor by only a few percent in turbulent flow",
            ),
            METHOD_PARAM,
        ),
        outputs=(
            Output("pressure_drop", "Total pressure drop, friction plus static head.", "kPa", "Δp"),
            Output("friction_pressure_drop", "Friction pressure drop.", "kPa", "Δp_f"),
            Output("static_pressure_change", "Static head of the mixture, ρ_h·g·Δz.", "kPa", "Δp_z"),
            Output("mixture_density", "Homogeneous (no-slip) density.", "kg/m**3", "ρ_h"),
            Output("mixture_velocity", "Velocity of the mixture, G/ρ_h.", "m/s", "v_h"),
            Output("void_fraction", "Volume fraction of gas without slip.", "1", "α"),
            Output("mixture_viscosity", "Mixture viscosity.", "mPa*s", "μ_h", intermediate=True),
            Output("mass_flux", "Mass flux ṁ/A.", "kg/(m**2*s)", "G", intermediate=True),
            Output("reynolds_number", "Reynolds number G·d/μ_h.", "1", "Re", intermediate=True),
            Output("friction_factor", "Darcy friction factor.", "1", "f", intermediate=True),
        ),
        formulas=(
            "1/ρ_h = x/ρ_g + (1 − x)/ρ_l",
            "McAdams: 1/μ_h = x/μ_g + (1 − x)/μ_l",
            "Re = G·d/μ_h",
            "Δp_f = f·(L/d)·G²/(2·ρ_h)",
            "Δp_z = ρ_h·g·Δz",
            "α = x·ρ_h/ρ_g",
        ),
        assumptions=(
            "Gas and liquid travel at the same velocity and are well mixed (bubbly, mist or dispersed flow).",
            "Quality and phase properties are constant along the length; no flashing or condensation.",
        ),
        limitations=(
            "No acceleration term: where the quality or pressure changes much along the line, divide it into "
            "segments and add the momentum change G²·Δ(1/ρ_h) by hand.",
            "With slip (stratified, slug, annular flow) the true liquid holdup is higher: friction is usually "
            "underestimated and the static head in risers is underestimated.",
            "No flow-pattern prediction and no check for choking of the two-phase mixture.",
        ),
        sources=(HOMOGENEOUS, COLEBROOK),
        related=("mechanical/P-424", "mechanical/P-304", "mechanical/P-401", "mechanical/P-430"),
        formula=_formula,
    )
)
