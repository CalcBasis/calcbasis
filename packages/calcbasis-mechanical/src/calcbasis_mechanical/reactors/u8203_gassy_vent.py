"""mechanical/U-8203 — vent area of a gassy or hybrid runaway."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import GAS_CONSTANT, missing, nonnegative, own, positive, scope_error, temperature
from ._relief import FLOW_FACTOR, MASS_FLUX, RELIEF_REVIEW, VOLUME, absolute, circle

CALC_ID = "mechanical/U-8203"


def _frozen_flux(void: float, pressure: float, density: float, back: float) -> float:
    """Highest flow per area of liquid with gas that expands at constant temperature."""

    def flux(eta: float) -> float:
        work = void * math.log(1.0 / eta) + (1.0 - void) * (1.0 - eta)
        return math.sqrt(2.0 * pressure * density * work) / (void * (1.0 / eta - 1.0) + 1.0)

    low, high = max(back / pressure, 1e-9), 1.0
    if void == 0.0:
        return flux(low)
    start = low
    for _ in range(200):
        a, b = low + (high - low) / 3.0, high - (high - low) / 3.0
        if flux(a) < flux(b):
            low = a
        else:
            high = b
    return max(flux((low + high) / 2.0), flux(start))


def _formula(v, ctx):
    pressure, kelvin = 1e5 * v["relief_pressure"], absolute(v["relief_temperature"])
    mass, density = v["mass"], v["mass"] / v["volume"]
    void = 1.0 - density / v["liquid_density"]
    if void < 0.0:
        raise scope_error(CALC_ID, "the liquid does not fit into the vessel.", "Check volume and liquid_density.")
    gas = mass * v["gas_rate"] / 1000.0
    gas *= v["reference_pressure"] / v["relief_pressure"] * kelvin / absolute(v["reference_temperature"])
    vapour = 0.0
    if v["heat_rate"] > 0.0:
        if v["evaporation_heat"] is None or v["vapour_molar_mass"] is None or v["mass_flux"] is None:
            raise missing(
                CALC_ID,
                "vapour needs evaporation_heat, vapour_molar_mass and mass_flux.",
                "Give all three, or leave heat_rate out for gas alone.",
            )
        vapour = mass * v["heat_rate"] / (1000.0 * v["evaporation_heat"])
        vapour *= GAS_CONSTANT * kelvin / (v["vapour_molar_mass"] / 1000.0 * pressure)
    flux = v["mass_flux"]
    if flux is None:
        if v["back_pressure"] >= v["relief_pressure"]:
            raise scope_error(CALC_ID, "the pressure behind the vent is not lower.", "Check back_pressure.")
        flux = v["flow_factor"] * _frozen_flux(void, pressure, density, 1e5 * v["back_pressure"])
    flow = (gas + vapour) * density
    return {
        "area": 1e4 * flow / flux,
        "diameter": 1000.0 * circle(flow / flux),
        "gas_flow": gas,
        "vapour_flow": vapour,
        "flow": flow,
        "void": void,
        "mass_flux_used": flux,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vent for a runaway reaction that makes gas, alone or with vapour",
        version="1.0.0",
        summary=(
            "Vent area for a decomposition that releases gas, or gas and vapour together, with a uniform "
            "two-phase mixture in the vent, from the gas rate of a test, the heat release and the flow per area."
        ),
        keywords=(
            "gassy reaction vent",
            "hybrid system relief",
            "decomposition gas rate",
            "DIERS gassy",
            "non-tempered",
            "peak gas generation",
            "two-phase relief",
            "产气反应泄放",
            "混合体系泄放",
            "分解产气速率",
            "紧急泄放",
            "两相泄放",
            "爆破片",
        ),
        inputs=(
            VOLUME,
            positive("mass", "Mass of the content; the start mass is on the safe side.", "kg", "m_0"),
            positive(
                "gas_rate",
                "Highest gas release per mass of content, as volume at the reference conditions.",
                "L/(kg*s)",
                "v_g",
            ),
            temperature(
                "reference_temperature",
                "Temperature at which the gas volume holds.",
                "t_r",
                required=False,
                default=0.0,
                default_reason="normal conditions",
            ),
            positive(
                "reference_pressure",
                "Absolute pressure at which the gas volume holds.",
                "bar",
                "p_r",
                required=False,
                default=1.01325,
                default_reason="normal conditions",
            ),
            temperature("relief_temperature", "Temperature of the content at the highest gas release.", "t_m"),
            positive("relief_pressure", "Pressure in the vessel during the relief, absolute.", "bar", "p_m"),
            nonnegative(
                "heat_rate",
                "Heat release per mass that evaporates liquid at this moment; 0 for gas alone.",
                "W/kg",
                "q",
                required=False,
                default=0.0,
                default_reason="no vapour",
            ),
            positive(
                "evaporation_heat", "Heat of evaporation; needed with a heat release.", "kJ/kg", "h_v", required=False
            ),
            positive(
                "vapour_molar_mass",
                "Molar mass of the vapour; needed with a heat release.",
                "g/mol",
                "M_v",
                required=False,
            ),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
            MASS_FLUX,
            FLOW_FACTOR,
            positive(
                "back_pressure",
                "Pressure behind the vent, absolute.",
                "bar",
                "p_b",
                required=False,
                default=1.01325,
                default_reason="vent to the air",
            ),
        ),
        outputs=(
            Output("area", "Flow area of the vent.", "cm**2", "A"),
            Output("diameter", "Diameter of a round vent.", "mm", "d"),
            Output("gas_flow", "Volume flow of the gas at the conditions in the vessel.", "m**3/s", "V_g"),
            Output("vapour_flow", "Volume flow of the vapour at the conditions in the vessel.", "m**3/s", "V_v"),
            Output("flow", "Mass flow of the mixture through the vent.", "kg/s", "w"),
            Output("void", "Gas share of the vessel.", "1", "α_0"),
            Output("mass_flux_used", "Mass flow per area.", "kg/(m**2*s)", "G_u"),
        ),
        formulas=(
            "V_g = m_0·v_g·(p_r/p_m)·(T_m/T_r), V_v = (m_0·q/h_v)·R·T_m/(M_v·p_m)",
            "w = (V_g + V_v)·m_0/V, A = w/G, α_0 = 1 − m_0/(V·ρ_L)",
            ("gas alone: G = F·√(2·p_m·m_0/V)·max √[α_0·ln(1/η) + (1 − α_0)·(1 − η)]/[α_0·(1/η − 1) + 1], η ≥ p_b/p_m"),
        ),
        assumptions=(
            (
                "The vent must pass the volume that is made, so that the pressure stays constant at the highest gas "
                "release."
            ),
            (
                "Gas and liquid leave as a uniform mixture with the mean density of the vessel; none of the content "
                "was lost before."
            ),
            ("Ideal gas. For gas alone the flow expands at constant temperature without slip and without evaporation."),
        ),
        limitations=(
            (
                "With vapour the flow per area must be given, for example from the omega method: a flashing mixture "
                "passes much less than gas with liquid."
            ),
            (
                "Scale the gas rate from a test at the same temperature and correct it for the thermal inertia of the "
                "test cell."
            ),
            "Liquid that foams or a vent line with bends and long runs needs a calculation of its own.",
        ),
        sources=(
            RELIEF_REVIEW,
            own(
                "Flow of gas with liquid without slip",
                "Integral of the pressure over the specific volume of a mixture whose gas expands at constant temperature; the highest flow over all pressures in the throat is the critical one.",
            ),
        ),
        related=(
            "mechanical/U-8201",
            "mechanical/U-8202",
            "mechanical/U-8101",
        ),
        formula=_formula,
    )
)
