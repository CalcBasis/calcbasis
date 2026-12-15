"""mechanical/P-425 — two-phase friction pressure drop: Friedel and Müller-Steinhagen-Heck."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p303_friction_factor import COLEBROOK, METHOD_PARAM, friction_factor
from .p304_darcy_weisbach import DIAMETER, LENGTH, ROUGHNESS, warn_rough
from .p423_homogeneous_two_phase import GAS_DENSITY, GAS_VISCOSITY, LIQUID_DENSITY, LIQUID_VISCOSITY, MASS_FLOW

CALC_ID = "mechanical/P-425"
G_N = 9.80665

FRIEDEL = Source(
    title="Friedel (1979) two-phase multiplier for horizontal and vertical upward flow",
    license_status="method_cited",
    note="φ_lo² = E + 3.24·F·H/(Fr^0.0454·We^0.035), with E = (1 − x)² + x²·ρ_l·f_go/(ρ_g·f_lo), "
    "F = x^0.78·(1 − x)^0.224, H = (ρ_l/ρ_g)^0.91·(μ_g/μ_l)^0.19·(1 − μ_g/μ_l)^0.7, and the Froude and Weber "
    "numbers on the homogeneous density. Friedel, European Two-Phase Flow Group Meeting, Ispra, 1979. The "
    "paper was not read; the form is the one in the open-source fluids library (MIT licence), function "
    "Friedel, and results were compared with it. Recommended in the literature for μ_l/μ_g below 1000.",
    url="https://fluids.readthedocs.io/fluids.two_phase.html",
)
MSH = Source(
    title="Müller-Steinhagen and Heck (1986) interpolation between all-liquid and all-gas flow",
    license_status="method_cited",
    note="Δp = G·(1 − x)^(1/3) + Δp_go·x³ with G = Δp_lo + 2·(Δp_go − Δp_lo)·x. Müller-Steinhagen and Heck, "
    "Chem. Eng. Process. 20 (1986). The paper was not read; the form is the one in the open-source fluids "
    "library (MIT licence), function Muller_Steinhagen_Heck, and results were compared with it.",
    url="https://fluids.readthedocs.io/fluids.two_phase.html",
)


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    rr = v["roughness"] / v["inside_diameter"]
    x = v["quality"]
    if not 0.0 < x < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: quality {x:g} is single-phase flow. No result is returned.",
            hint="Use mechanical/P-304 for all-liquid flow and mechanical/P-405 for all-gas flow.",
        )
    rho_l, rho_g = v["liquid_density"], v["gas_density"]
    mu_l, mu_g = v["liquid_viscosity"] * 1e-3, v["gas_viscosity"] * 1e-3
    if rho_g >= rho_l or mu_g >= mu_l:
        raise CalcError(
            "invalid_value",
            "The gas density and viscosity must both be lower than those of the liquid.",
            hint="Check that the gas and liquid properties are not swapped.",
        )
    flux = v["mass_flow"] / (math.pi / 4.0 * d**2)
    method = v["method"]
    warn_rough(rr, ctx)
    re_lo, re_go = flux * d / mu_l, flux * d / mu_g
    f_lo = friction_factor(re_lo, rr, method, ctx)
    f_go = friction_factor(re_go, rr, method, ctx)
    dp_lo = f_lo * v["length"] / d * flux**2 / (2.0 * rho_l)
    dp_go = f_go * v["length"] / d * flux**2 / (2.0 * rho_g)
    out = {
        "mass_flux": flux,
        "liquid_only_pressure_drop": dp_lo / 1e3,
        "gas_only_pressure_drop": dp_go / 1e3,
        "liquid_reynolds_number": re_lo,
        "gas_reynolds_number": re_go,
    }
    if v["correlation"] == "friedel":
        sigma = v["surface_tension"]
        if sigma is None:
            raise CalcError(
                "missing_input",
                "surface_tension is required for the friedel correlation.",
                hint="Give the gas-liquid surface tension in mN/m (water-air at 20 °C is about 72.8).",
            )
        sigma *= 1e-3
        rho_h = 1.0 / (x / rho_g + (1.0 - x) / rho_l)
        froude = flux**2 / (G_N * d * rho_h**2)
        weber = flux**2 * d / (sigma * rho_h)
        e = (1.0 - x) ** 2 + x**2 * rho_l * f_go / (rho_g * f_lo)
        f = x**0.78 * (1.0 - x) ** 0.224
        h = (rho_l / rho_g) ** 0.91 * (mu_g / mu_l) ** 0.19 * (1.0 - mu_g / mu_l) ** 0.7
        multiplier = e + 3.24 * f * h / (froude**0.0454 * weber**0.035)
        total = multiplier * dp_lo
        out.update(froude_number=froude, weber_number=weber)
        if mu_l / mu_g > 1000.0:
            ctx.warn(
                "viscosity_ratio_above_range",
                f"μ_l/μ_g = {mu_l / mu_g:.0f} is above 1000, the limit usually quoted for the Friedel "
                "correlation; lockhart_martinelli (mechanical/P-424) is the usual choice for viscous liquids.",
            )
    else:
        if v["surface_tension"] is not None:
            ctx.warn("surface_tension_ignored", "surface_tension is not used by muller_steinhagen_heck.")
        total = (dp_lo + 2.0 * (dp_go - dp_lo) * x) * (1.0 - x) ** (1.0 / 3.0) + dp_go * x**3
        multiplier = total / dp_lo
    out.update(pressure_drop=total / 1e3, pressure_gradient=total / v["length"], multiplier=multiplier)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two-phase friction pressure drop: Friedel and Müller-Steinhagen-Heck",
        version="1.0.0",
        summary=(
            "Friction pressure drop of gas-liquid flow in a pipe from the drops of the whole flow as liquid "
            "and as gas. friedel: Δp = φ_lo²·Δp_lo with a multiplier that depends on quality, property "
            "ratios and the Froude and Weber numbers. muller_steinhagen_heck: an interpolation between "
            "Δp_lo and Δp_go that needs no surface tension. Single-phase drops use the Darcy friction "
            "factor of mechanical/P-303."
        ),
        keywords=(
            "Friedel correlation",
            "Müller-Steinhagen Heck",
            "Muller-Steinhagen and Heck",
            "two-phase friction pressure drop",
            "two-phase multiplier",
            "两相流摩擦压降",
            "Friedel 关联式",
            "两相乘子",
        ),
        inputs=(
            Param(
                "correlation",
                "friedel or muller_steinhagen_heck. No default: the two can differ by tens of percent, and "
                "the choice should be deliberate (see the guidance).",
                kind="choice",
                choices=("friedel", "muller_steinhagen_heck"),
            ),
            DIAMETER,
            LENGTH,
            ROUGHNESS,
            MASS_FLOW,
            Param(
                "quality",
                "Mass fraction of gas or vapour in the total flow; strictly between 0 and 1.",
                symbol="x",
                hard_min=0.0,
                hard_max=1.0,
            ),
            LIQUID_DENSITY,
            GAS_DENSITY,
            LIQUID_VISCOSITY,
            GAS_VISCOSITY,
            Param(
                "surface_tension",
                "Surface tension between gas and liquid. Required for friedel; not used otherwise. No default.",
                unit="mN/m",
                symbol="σ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=500.0,
                range_reason="above the surface tension of ordinary liquids (water about 73 mN/m); check the unit.",
            ),
            METHOD_PARAM,
        ),
        outputs=(
            Output("pressure_drop", "Two-phase friction pressure drop.", "kPa", "Δp_f"),
            Output("pressure_gradient", "Friction pressure drop per metre.", "Pa/m"),
            Output("multiplier", "Two-phase multiplier on the all-liquid drop, Δp_f/Δp_lo.", "1"),
            Output("liquid_only_pressure_drop", "Drop of the whole mass flow as liquid.", "kPa", intermediate=True),
            Output("gas_only_pressure_drop", "Drop of the whole mass flow as gas.", "kPa", intermediate=True),
            Output("froude_number", "Fr = G²/(g·d·ρ_h²); friedel only.", "1", "Fr", intermediate=True),
            Output("weber_number", "We = G²·d/(σ·ρ_h); friedel only.", "1", "We", intermediate=True),
            Output("mass_flux", "Total mass flux ṁ/A.", "kg/(m**2*s)", "G", intermediate=True),
            Output("liquid_reynolds_number", "Reynolds number of the whole flow as liquid.", "1", intermediate=True),
            Output("gas_reynolds_number", "Reynolds number of the whole flow as gas.", "1", intermediate=True),
        ),
        formulas=(
            "Δp_f = φ_lo²·Δp_lo, φ_lo² = E + 3.24·F·H/(Fr^0.0454·We^0.035)",
            "E = (1 − x)² + x²·ρ_l·f_go/(ρ_g·f_lo), F = x^0.78·(1 − x)^0.224",
            "H = (ρ_l/ρ_g)^0.91·(μ_g/μ_l)^0.19·(1 − μ_g/μ_l)^0.7",
            "Fr = G²/(g·d·ρ_h²), We = G²·d/(σ·ρ_h), 1/ρ_h = x/ρ_g + (1 − x)/ρ_l",
            "Δp_f = [Δp_lo + 2·(Δp_go − Δp_lo)·x]·(1 − x)^(1/3) + Δp_go·x³ (Müller-Steinhagen-Heck)",
        ),
        assumptions=(
            "Steady flow with constant quality and properties along the length; friction only.",
            "Δp_lo and Δp_go are Darcy-Weisbach drops of the total mass flow with liquid or gas properties.",
            "Standard gravity in the Froude number.",
        ),
        limitations=(
            "Friction only: add the static head in inclined or vertical lines (mechanical/P-429 gives a void "
            "fraction) and the acceleration term where the quality changes.",
            "Empirical correlations with a scatter of about ±30 % against data; neither accounts for the flow pattern.",
            "Friedel is for horizontal and vertical upward flow and is usually recommended for μ_l/μ_g below "
            "1000; it is not for vertical downward flow.",
            "Müller-Steinhagen-Heck is a curve fit through the single-phase limits and is weakest at very "
            "high quality with low mass flux.",
        ),
        sources=(FRIEDEL, MSH, COLEBROOK),
        related=("mechanical/P-424", "mechanical/P-423", "mechanical/P-429"),
        formula=_formula,
    )
)
