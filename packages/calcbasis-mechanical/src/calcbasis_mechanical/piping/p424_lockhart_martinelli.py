"""mechanical/P-424 — two-phase friction pressure drop: Lockhart-Martinelli (Chisholm C) and Chisholm B."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p303_friction_factor import COLEBROOK, METHOD_PARAM, RE_LAMINAR, friction_factor
from .p304_darcy_weisbach import DIAMETER, LENGTH, ROUGHNESS, warn_rough
from .p423_homogeneous_two_phase import GAS_DENSITY, GAS_VISCOSITY, LIQUID_DENSITY, LIQUID_VISCOSITY, MASS_FLOW

CALC_ID = "mechanical/P-424"

LOCKHART_MARTINELLI = Source(
    title="Lockhart and Martinelli (1949) two-phase multiplier in Chisholm's (1967) algebraic form",
    license_status="method_cited",
    note="φ_l² = 1 + C/X + 1/X², X² = Δp_l/Δp_g, where Δp_l and Δp_g are the drops of each phase flowing alone "
    "in the pipe; C = 20, 12, 10 or 5 for turbulent-turbulent, laminar-turbulent, turbulent-laminar and "
    "laminar-laminar liquid-gas flow. Lockhart and Martinelli, Chem. Eng. Prog. 45 (1949); Chisholm, Int. J. "
    "Heat Mass Transfer 10 (1967). The papers were not consulted; the form is the one in two-phase flow texts "
    "and in the open-source fluids library (MIT licence).",
)
CHISHOLM = Source(
    title="Chisholm (1973) B-coefficient correlation",
    license_status="method_cited",
    note="φ_lo² = 1 + (Γ² − 1)·(B·x^0.875·(1 − x)^0.875 + x^1.75), Γ² = Δp_go/Δp_lo, with B from Γ and the mass "
    "flux. Chisholm, Int. J. Heat Mass Transfer 16 (1973). The paper was not consulted; the B table is the one "
    "in the open-source fluids library (MIT licence), and results were compared with that library.",
    url="https://fluids.readthedocs.io/fluids.two_phase.html",
)


def chisholm_b(gamma: float, flux: float) -> float:
    if gamma <= 9.5:
        if flux <= 500.0:
            return 4.8
        if flux < 1900.0:
            return 2400.0 / flux
        return 55.0 / math.sqrt(flux)
    if gamma <= 28.0:
        if flux <= 600.0:
            return 520.0 / (gamma * math.sqrt(flux))
        return 21.0 / gamma
    return 15000.0 / (gamma**2 * math.sqrt(flux))


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    rr = v["roughness"] / v["inside_diameter"]
    x = v["quality"]
    if not 0.0 < x < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: quality {x:g} is single-phase flow; the two-phase "
            "multiplier needs both phases present. No result is returned.",
            hint="Use mechanical/P-304 for all-liquid flow and mechanical/P-405 for all-gas flow.",
        )
    rho_l, rho_g = v["liquid_density"], v["gas_density"]
    mu_l, mu_g = v["liquid_viscosity"] * 1e-3, v["gas_viscosity"] * 1e-3
    flux = v["mass_flow"] / (math.pi / 4.0 * d**2)
    length_term = v["length"] / d
    method = v["method"]

    def alone(phase_flux: float, rho: float, mu: float) -> tuple[float, float]:
        re = phase_flux * d / mu
        return re, friction_factor(re, rr, method, ctx) * length_term * phase_flux**2 / (2.0 * rho)

    warn_rough(rr, ctx)
    if rho_g >= rho_l:
        ctx.warn(
            "gas_denser_than_liquid",
            f"The gas density ({rho_g:g} kg/m³) is not below the liquid density ({rho_l:g} kg/m³); check that "
            "the two were not swapped.",
        )
    out = {"mass_flux": flux}
    if v["correlation"] == "lockhart_martinelli":
        re_l, dp_l = alone(flux * (1.0 - x), rho_l, mu_l)
        re_g, dp_g = alone(flux * x, rho_g, mu_g)
        liquid_turbulent, gas_turbulent = re_l >= RE_LAMINAR, re_g >= RE_LAMINAR
        c = {(True, True): 20.0, (False, True): 12.0, (True, False): 10.0, (False, False): 5.0}[
            (liquid_turbulent, gas_turbulent)
        ]
        big_x = math.sqrt(dp_l / dp_g)
        multiplier = 1.0 + c / big_x + 1.0 / big_x**2
        out.update(martinelli_parameter=big_x, chisholm_c=c)
        if flux > 2000.0:
            ctx.warn(
                "high_mass_flux",
                f"Mass flux {flux:.0f} kg/(m²·s): the Lockhart-Martinelli curves came from low-pressure tests "
                "in small pipes and tend to overpredict at high mass flux; the chisholm_b correlation is the "
                "usual choice there.",
            )
    else:
        re_l, dp_l = alone(flux, rho_l, mu_l)
        re_g, dp_g = alone(flux, rho_g, mu_g)
        gamma = math.sqrt(dp_g / dp_l)
        b = chisholm_b(gamma, flux)
        multiplier = 1.0 + (gamma**2 - 1.0) * (b * (x * (1.0 - x)) ** 0.875 + x**1.75)
        out.update(property_ratio=gamma, b_coefficient=b)
    total = multiplier * dp_l
    out.update(
        pressure_drop=total / 1e3,
        pressure_gradient=total / v["length"],
        multiplier=multiplier,
        liquid_pressure_drop=dp_l / 1e3,
        gas_pressure_drop=dp_g / 1e3,
        liquid_reynolds_number=re_l,
        gas_reynolds_number=re_g,
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two-phase friction pressure drop: Lockhart-Martinelli and Chisholm",
        version="1.0.0",
        summary=(
            "Friction pressure drop of gas-liquid flow in a pipe by a separated-flow two-phase multiplier. "
            "lockhart_martinelli: Δp = φ_l²·Δp_l with φ_l² = 1 + C/X + 1/X² and X² = Δp_l/Δp_g for each phase "
            "flowing alone (C = 5 to 20 by flow regime of the phases). chisholm_b: Δp = φ_lo²·Δp_lo with "
            "φ_lo² = 1 + (Γ² − 1)·(B·x^0.875·(1 − x)^0.875 + x^1.75) and Γ² = Δp_go/Δp_lo for the whole flow as "
            "liquid or as gas. Single-phase drops use the Darcy friction factor of mechanical/P-303."
        ),
        keywords=(
            "Lockhart-Martinelli",
            "Chisholm correlation",
            "two-phase multiplier",
            "two-phase friction pressure drop",
            "Martinelli parameter",
            "separated flow model",
            "两相流压降",
            "洛克哈特-马蒂内利",
        ),
        inputs=(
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
                "correlation",
                "lockhart_martinelli (each phase alone, constant C) or chisholm_b (whole flow as liquid and as "
                "gas, coefficient B from the mass flux).",
                kind="choice",
                choices=("lockhart_martinelli", "chisholm_b"),
                default="lockhart_martinelli",
                default_reason="the classical method and the usual first estimate at low pressure and moderate "
                "mass flux; chisholm_b is generally preferred above about 2000 kg/(m²·s)",
            ),
            METHOD_PARAM,
        ),
        outputs=(
            Output("pressure_drop", "Two-phase friction pressure drop.", "kPa", "Δp_f"),
            Output("pressure_gradient", "Friction pressure drop per metre.", "Pa/m"),
            Output(
                "multiplier",
                "Two-phase multiplier: φ_l² on the liquid-alone drop (lockhart_martinelli) or φ_lo² on the "
                "all-liquid drop (chisholm_b).",
                "1",
            ),
            Output(
                "liquid_pressure_drop",
                "Drop of the liquid flowing alone (lockhart_martinelli) or of the whole flow as liquid (chisholm_b).",
                "kPa",
                intermediate=True,
            ),
            Output(
                "gas_pressure_drop",
                "Drop of the gas flowing alone (lockhart_martinelli) or of the whole flow as gas (chisholm_b).",
                "kPa",
                intermediate=True,
            ),
            Output("martinelli_parameter", "X = √(Δp_l/Δp_g); lockhart_martinelli only.", "1", "X", intermediate=True),
            Output("chisholm_c", "Constant C; lockhart_martinelli only.", "1", "C", intermediate=True),
            Output("property_ratio", "Γ = √(Δp_go/Δp_lo); chisholm_b only.", "1", "Γ", intermediate=True),
            Output("b_coefficient", "Coefficient B; chisholm_b only.", "1", "B", intermediate=True),
            Output("mass_flux", "Total mass flux ṁ/A.", "kg/(m**2*s)", "G", intermediate=True),
            Output("liquid_reynolds_number", "Reynolds number used for the liquid drop.", "1", intermediate=True),
            Output("gas_reynolds_number", "Reynolds number used for the gas drop.", "1", intermediate=True),
        ),
        formulas=(
            "X² = Δp_l/Δp_g",
            "φ_l² = 1 + C/X + 1/X²",
            "Δp_f = φ_l²·Δp_l",
            "Γ² = Δp_go/Δp_lo",
            "φ_lo² = 1 + (Γ² − 1)·(B·x^0.875·(1 − x)^0.875 + x^1.75)",
            "Δp_f = φ_lo²·Δp_lo",
        ),
        assumptions=(
            "Steady flow with constant quality and properties along the length; friction only.",
            "A phase is taken as turbulent at a Reynolds number of 2000 or more; C = 20 (both turbulent), 12 "
            "(liquid laminar, gas turbulent), 10 (liquid turbulent, gas laminar), 5 (both laminar).",
            "chisholm_b uses the smooth-pipe exponent n = 0.25 in the multiplier; B = 4.8, 2400/G or 55/√G for "
            "Γ ≤ 9.5 (G ≤ 500, < 1900, above); 520/(Γ·√G) or 21/Γ for Γ ≤ 28 (G ≤ 600, above); "
            "15000/(Γ²·√G) beyond.",
        ),
        limitations=(
            "Friction only: add the static head in inclined lines (it needs a void-fraction correlation) and "
            "the acceleration term where the quality changes.",
            "Empirical correlations with a scatter of ±30 % and more against data; they were developed for "
            "horizontal flow and take no account of the flow pattern.",
            "The original Lockhart-Martinelli work used its own smooth-pipe friction laws; here the "
            "single-phase drops follow the chosen friction factor formula and the pipe roughness.",
        ),
        sources=(LOCKHART_MARTINELLI, CHISHOLM, COLEBROOK),
        related=("mechanical/P-423", "mechanical/P-304", "mechanical/P-303"),
        formula=_formula,
    )
)
