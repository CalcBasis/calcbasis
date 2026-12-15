"""mechanical/P-427 — gas-liquid flow regime in a horizontal pipe (Mandhane, Gregory and Aziz map)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER
from .p423_homogeneous_two_phase import GAS_DENSITY, GAS_VISCOSITY, LIQUID_DENSITY, LIQUID_VISCOSITY, MASS_FLOW

CALC_ID = "mechanical/P-427"

FT = 0.3048
REGIMES = {
    "stratified": 1,
    "wave": 2,
    "elongated bubble": 3,
    "slug": 4,
    "annular mist": 5,
    "dispersed bubble": 6,
}

MAP = Source(
    title="Mandhane, Gregory and Aziz, A flow pattern map for gas-liquid flow in horizontal pipes, Int. J. "
    "Multiphase Flow 1 (1974) 537-553",
    license_status="method_cited",
    note="The map plots superficial liquid velocity against superficial gas velocity (ft/s) with the transition "
    "lines given as power-law segments, shifted by the physical property factors X = (ρ_g/1.294)^0.333·"
    "(ρ_l·0.0724/(999.55·σ))^0.25·(μ_g/1.8e-5)^0.2 and Y = (ρ_l·0.0724/(999.55·σ))^0.25·(μ_l/1e-3)^0.2 relative "
    "to air and water (0.0808 lb/ft³, 62.4 lb/ft³, 72.4 dyn/cm, 0.018 cP and 1 cP). The segment coefficients "
    "and the factors are those coded in the open-source fluids library (MIT licence, C. Bell), which states "
    "that it was validated against the Fortran listing in the paper. One deliberate difference: the SI line "
    "of that library multiplies the gas viscosity by 1.8e5 where its own imperial form divides by 0.018 cP, "
    "which makes X 1.265 times larger; here the gas viscosity is divided by 1.8e-5 Pa·s so that X = 1 for "
    "air and water. Regimes were compared with the library at points away from the boundaries. The paper "
    "itself was not read, so the exponents are not checked against the original.",
    url="https://fluids.readthedocs.io/fluids.two_phase.html",
)


def regime(v_sl: float, v_sg: float, rho_l: float, rho_g: float, mu_l: float, mu_g: float, sigma: float):
    """Regime name and the property factors; velocities in m/s, SI properties."""
    vsl, vsg = v_sl / FT, v_sg / FT
    prop = math.sqrt(math.sqrt(rho_l * 0.0724 / (999.552 * sigma)))
    x1 = (rho_g / 1.294292) ** 0.333 * prop * (mu_g / 1.8e-5) ** 0.2
    y1 = prop * (mu_l * 1e3) ** 0.2
    if vsl < 14.0 * y1:
        if vsl <= 0.1:
            y1345 = 14.0 * (vsl / 0.1) ** -0.368
        elif vsl <= 0.2:
            y1345 = 14.0 * (vsl / 0.1) ** -0.415
        elif vsl <= 1.15:
            y1345 = 10.5 * (vsl / 0.2) ** -0.816
        elif vsl <= 4.8:
            y1345 = 2.5
        else:
            y1345 = 2.5 * (vsl / 4.8) ** 0.248
        if vsl <= 0.1:
            y456 = 70.0 * (vsl / 0.01) ** -0.0675
        elif vsl <= 0.3:
            y456 = 60.0 * (vsl / 0.1) ** -0.415
        elif vsl <= 0.56:
            y456 = 38.0 * (vsl / 0.3) ** 0.0813
        elif vsl <= 1.0:
            y456 = 40.0 * (vsl / 0.56) ** 0.385
        elif vsl <= 2.5:
            y456 = 50.0 * (vsl / 1.0) ** 0.756
        else:
            y456 = 100.0 * (vsl / 2.5) ** 0.463
        y45, y31 = 0.3 * y1, 0.5 / y1
        y1345 *= x1
        y456 *= x1
        if vsg <= y1345:
            name = "elongated bubble" if vsl >= y31 else "stratified"
        elif vsg <= y456:
            name = "slug" if vsl > y45 else "wave"
        else:
            name = "annular mist"
    elif vsg <= 230.0 * (vsl / 14.0) ** 0.206 * x1:
        name = "dispersed bubble"
    else:
        name = "annular mist"
    return name, x1, y1


def _formula(v, ctx):
    x = v["quality"]
    if not 0.0 < x < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: quality {x:g} is single-phase flow. No result is returned.",
            hint="A flow regime map needs both gas and liquid flowing.",
        )
    rho_l, rho_g = v["liquid_density"], v["gas_density"]
    if rho_g >= rho_l:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the gas density must be below the liquid density.",
            hint="Check which phase is which.",
        )
    d = v["inside_diameter"] * 1e-3
    area = math.pi / 4.0 * d**2
    v_sl = v["mass_flow"] * (1.0 - x) / (rho_l * area)
    v_sg = v["mass_flow"] * x / (rho_g * area)
    name, x1, y1 = regime(
        v_sl, v_sg, rho_l, rho_g, v["liquid_viscosity"] * 1e-3, v["gas_viscosity"] * 1e-3, v["surface_tension"] * 1e-3
    )
    ctx.warn("flow_regime", f"Predicted flow regime: {name}.")
    if name == "slug":
        ctx.warn(
            "slug_flow",
            "Slug flow loads bends and supports with moving liquid slugs (mechanical/P-431) and makes the "
            "pressure fluctuate; avoid it where possible by changing the line size.",
        )
    if not 12.0 <= v["inside_diameter"] <= 170.0:
        ctx.warn(
            "outside_map_data",
            "The map was drawn from data for pipes of about 12 to 165 mm bore; outside that range it is an "
            "extrapolation.",
        )
    return {
        "regime_code": float(REGIMES[name]),
        "superficial_liquid_velocity": v_sl,
        "superficial_gas_velocity": v_sg,
        "gas_property_factor": x1,
        "liquid_property_factor": y1,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal two-phase flow regime (Mandhane map)",
        version="1.0.0",
        summary=(
            "Flow regime of gas and liquid flowing together in a horizontal pipe from the superficial "
            "velocities on the Mandhane, Gregory and Aziz map with its physical property corrections: "
            "stratified, wave, elongated bubble, slug, annular mist or dispersed bubble."
        ),
        keywords=(
            "flow regime map",
            "Mandhane map",
            "two-phase flow pattern",
            "slug flow prediction",
            "superficial velocity",
            "流型图",
            "两相流流型",
            "段塞流判别",
        ),
        inputs=(
            MASS_FLOW,
            Param(
                "quality",
                "Mass fraction of gas or vapour in the total flow; strictly between 0 and 1.",
                symbol="x",
                hard_min=0.0,
                hard_max=1.0,
            ),
            DIAMETER,
            LIQUID_DENSITY,
            GAS_DENSITY,
            LIQUID_VISCOSITY,
            GAS_VISCOSITY,
            Param(
                "surface_tension",
                "Gas-liquid surface tension (water-air at 20 °C is about 72.8 mN/m). No default.",
                unit="mN/m",
                symbol="σ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "regime_code",
                "Flow regime as a number: 1 stratified, 2 wave, 3 elongated bubble, 4 slug, 5 annular mist, "
                "6 dispersed bubble. The name is also given in the flow_regime note.",
                "1",
            ),
            Output("superficial_liquid_velocity", "Liquid flow over the whole pipe area.", "m/s", "v_sl"),
            Output("superficial_gas_velocity", "Gas flow over the whole pipe area.", "m/s", "v_sg"),
            Output(
                "gas_property_factor",
                "Property factor X applied to the gas-velocity boundaries.",
                "1",
                "X",
                intermediate=True,
            ),
            Output(
                "liquid_property_factor",
                "Property factor Y applied to the liquid-velocity boundaries.",
                "1",
                "Y",
                intermediate=True,
            ),
        ),
        formulas=(
            "v_sl = ṁ·(1 − x)/(ρ_l·A), v_sg = ṁ·x/(ρ_g·A), A = π·d²/4",
            "X = (ρ_g/1.294)^0.333·(ρ_l·0.0724/(999.55·σ))^0.25·(μ_g/1.8e-5)^0.2",
            "Y = (ρ_l·0.0724/(999.55·σ))^0.25·(μ_l/1e-3)^0.2",
            "regime: position of (v_sg, v_sl) against the map's boundary segments scaled by X and Y",
        ),
        assumptions=(
            "Horizontal pipe, steady fully developed gas-liquid flow.",
            "Boundaries are drawn as lines, but the change of regime is gradual; near a boundary either "
            "regime may occur.",
        ),
        limitations=(
            "Horizontal only: a few degrees of slope move the stratified boundaries strongly. Vertical flow "
            "needs a different map.",
            "An empirical map from mostly air-water data in small pipes; for large pipelines and high pressure "
            "a mechanistic model (Taitel and Dukler) is preferred.",
            "Gives the regime only; pressure drop is in mechanical/P-424 and P-425.",
        ),
        sources=(MAP,),
        related=("mechanical/P-423", "mechanical/P-424", "mechanical/P-425", "mechanical/P-429", "mechanical/P-431"),
        formula=_formula,
    )
)
