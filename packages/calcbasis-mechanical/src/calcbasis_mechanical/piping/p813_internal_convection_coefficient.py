"""mechanical/P-813 — heat transfer coefficient for single-phase flow inside a pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY, DIAMETER, FLOW, VISCOSITY
from .p808_fluid_temperature_drop import SPECIFIC_HEAT

CALC_ID = "mechanical/P-813"

GNIELINSKI = Source(
    title="Gnielinski (1976) correlation for turbulent and transitional flow in tubes",
    license_status="method_cited",
    note="Nu = (f/8)·(Re − 1000)·Pr/(1 + 12.7·√(f/8)·(Pr^(2/3) − 1)), stated for 2300 ≤ Re ≤ 5·10⁶ and "
    "0.5 < Pr ≤ 2000, with the smooth-tube friction factor f = (0.790·ln Re − 1.64)⁻² (Petukhov) unless one is "
    "given. Compared with the open-source ht library (MIT licence); the paper was not read.",
    url="https://ht.readthedocs.io/en/latest/ht.conv_internal.html",
)
DITTUS_BOELTER = Source(
    title="Dittus-Boelter equation in its usual textbook form",
    license_status="method_cited",
    note="Nu = 0.023·Re^0.8·Pr^n with n = 0.4 when the fluid is heated and 0.3 when it is cooled, for "
    "Re above 10 000 and 0.6 ≤ Pr ≤ 160. Given as a comparison value. Compared with the ht library.",
    url="https://ht.readthedocs.io/en/latest/ht.conv_internal.html",
)
LAMINAR = Source(
    title="Fully developed laminar flow in a circular tube: Nu = 3.66 at constant wall temperature",
    license_status="public_domain",
    note="Analytical result (Graetz problem) found in any heat transfer text; 4.36 applies at constant heat flux.",
)


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    q = v["volumetric_flow"] / 3600.0
    rho, mu = v["density"], v["dynamic_viscosity"] * 1e-3
    cp, k = v["specific_heat"], v["thermal_conductivity"]
    velocity = q / (math.pi / 4.0 * d**2)
    reynolds = rho * velocity * d / mu
    prandtl = cp * mu / k
    out = {"reynolds_number": reynolds, "prandtl_number": prandtl, "velocity": velocity}
    if reynolds < 2300.0:
        nusselt = 3.66
        ctx.warn(
            "laminar_flow",
            f"Re = {reynolds:.0f}: laminar flow. Nu = 3.66 is the fully developed value at constant wall "
            "temperature; near the inlet and with natural convection in the pipe the coefficient is higher.",
        )
    else:
        f = v["friction_factor"]
        if f is None:
            f = (0.790 * math.log(reynolds) - 1.64) ** -2
        out["friction_factor_used"] = f
        nusselt = (
            (f / 8.0)
            * (reynolds - 1000.0)
            * prandtl
            / (1.0 + 12.7 * math.sqrt(f / 8.0) * (prandtl ** (2.0 / 3.0) - 1.0))
        )
        if reynolds < 4000.0:
            ctx.warn(
                "transitional_flow",
                f"Re = {reynolds:.0f} is in the transition range, where the flow may be laminar or turbulent "
                "and the coefficient is uncertain by a factor of two or more.",
            )
        if reynolds >= 10000.0:
            exponent = 0.4 if v["fluid_is"] == "heated" else 0.3
            out["nusselt_dittus_boelter"] = 0.023 * reynolds**0.8 * prandtl**exponent
    if not 0.5 < prandtl <= 2000.0:
        ctx.warn(
            "prandtl_outside_range",
            f"Pr = {prandtl:.3g} is outside 0.5 to 2000. Liquid metals (very low Pr) and very viscous liquids "
            "need other correlations.",
        )
    out["nusselt_number"] = nusselt
    out["heat_transfer_coefficient"] = nusselt * k / d
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat transfer coefficient inside a pipe",
        version="1.0.0",
        summary=(
            "Convective heat transfer coefficient between a single-phase fluid and the wall of the pipe it "
            "flows in. Turbulent and transitional flow use the Gnielinski correlation, laminar flow the fully "
            "developed value Nu = 3.66; the Dittus-Boelter value is given for comparison above Re = 10 000."
        ),
        keywords=(
            "internal convection coefficient",
            "pipe heat transfer coefficient",
            "Gnielinski correlation",
            "Dittus-Boelter",
            "Nusselt number pipe flow",
            "管内对流换热系数",
            "努塞尔数",
            "管内传热",
        ),
        inputs=(
            DIAMETER,
            FLOW,
            DENSITY,
            VISCOSITY,
            SPECIFIC_HEAT,
            Param(
                "thermal_conductivity",
                "Thermal conductivity of the fluid at its bulk temperature (water at 20 °C about 0.60 W/(m·K), "
                "light oils about 0.13, air about 0.026). No default.",
                unit="W/(m*K)",
                symbol="k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fluid_is",
                "Whether the fluid is 'heated' or 'cooled' by the wall. Only the Dittus-Boelter comparison value "
                "depends on it. No default.",
                kind="choice",
                choices=("heated", "cooled"),
            ),
            Param(
                "friction_factor",
                "Darcy friction factor to use in the Gnielinski correlation, for a rough pipe (mechanical/P-303). "
                "Optional: the smooth-tube value is used when it is left out.",
                symbol="f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.2,
            ),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Inside film coefficient.", "W/(m**2*K)", "h_i"),
            Output("nusselt_number", "Nusselt number used.", "1", "Nu"),
            Output("reynolds_number", "Reynolds number.", "1", "Re"),
            Output("prandtl_number", "Prandtl number.", "1", "Pr"),
            Output(
                "nusselt_dittus_boelter", "Dittus-Boelter Nusselt number, for comparison (Re ≥ 10 000).", "1", "Nu_DB"
            ),
            Output("velocity", "Mean velocity.", "m/s", "v", intermediate=True),
            Output(
                "friction_factor_used", "Friction factor in the Gnielinski correlation.", "1", "f", intermediate=True
            ),
        ),
        formulas=(
            "Re = ρ·v·d/μ, Pr = c_p·μ/k",
            "Nu = (f/8)·(Re − 1000)·Pr/(1 + 12.7·√(f/8)·(Pr^(2/3) − 1)) for Re ≥ 2300",
            "f = (0.790·ln Re − 1.64)⁻² (smooth tube)",
            "Nu = 3.66 for Re < 2300",
            "h_i = Nu·k/d",
        ),
        assumptions=(
            "Fully developed flow in a straight circular pipe; properties at the bulk temperature.",
            "No correction for the change of viscosity between bulk and wall.",
            "No phase change.",
        ),
        limitations=(
            "Short pipes (less than about 10 diameters in turbulent flow, much more in laminar flow) have a "
            "higher mean coefficient than this fully developed value.",
            "Large wall-to-bulk temperature differences in viscous liquids need a viscosity-ratio correction.",
            "Boiling, condensation, liquid metals, non-Newtonian fluids and supercritical fluids are not covered.",
        ),
        sources=(GNIELINSKI, DITTUS_BOELTER, LAMINAR),
        related=("mechanical/P-301", "mechanical/P-303", "mechanical/P-808", "mechanical/P-802"),
        formula=_formula,
    )
)
