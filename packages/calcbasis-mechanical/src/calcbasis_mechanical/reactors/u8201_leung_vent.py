"""mechanical/U-8201 — vent area of a tempered runaway by the method of Leung."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import missing, own, positive, scope_error, temperature
from ._relief import (
    EVAPORATION,
    FLOW_FACTOR,
    MASS,
    MASS_FLUX,
    RELIEF_REVIEW,
    SPECIFIC_HEAT,
    VOLUME,
    absolute,
    circle,
    flashing_flux,
    quotient,
)

CALC_ID = "mechanical/U-8201"


def _formula(v, ctx):
    ts, tm = absolute(v["set_temperature"]), absolute(v["peak_temperature"])
    if tm < ts:
        raise scope_error(CALC_ID, "the highest temperature is below that at the set pressure.", "Check both.")
    out = {}
    if (v["set_pressure"] is None) != (v["peak_pressure"] is None):
        raise missing(CALC_ID, "one of the pressures is missing.", "Give set_pressure and peak_pressure, or neither.")
    if v["set_pressure"] is not None:
        over = v["peak_pressure"] / v["set_pressure"] - 1.0
        if not 0.0 <= over <= 0.5:
            raise scope_error(CALC_ID, "the method holds for an overpressure of 0 to 50 %.", "Check the pressures.")
        out["overpressure"] = 100.0 * over
    ratio = quotient(CALC_ID, v, (ts + tm) / 2.0)
    heat = 500.0 * (v["heat_rate"] + v["peak_heat_rate"]) / 1000.0
    mass, volume = v["mass"], v["volume"]
    boiling = volume * ratio / mass
    flow = mass * heat / (math.sqrt(boiling) + math.sqrt(1000.0 * v["specific_heat"] * (tm - ts))) ** 2
    flux = flashing_flux(v, ratio, ts)
    left = math.sqrt(flow * volume * ratio / heat)
    out |= {
        "area": 1e4 * flow / flux,
        "diameter": 1000.0 * circle(flow / flux),
        "flow": flow,
        "mass_flux_used": flux,
        "area_without_rise": 1e4 * mass * heat / boiling / flux,
        "peak_time": max(0.0, mass - left) / flow,
        "mass_at_peak": min(mass, left),
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vent for a runaway reaction that boils: area by the method of Leung",
        version="1.0.0",
        summary=(
            "Area of a rupture disc or vent for a runaway reaction whose heat goes into boiling, with a two-phase "
            "mixture leaving the vessel, for the overpressure that is allowed."
        ),
        keywords=(
            "DIERS",
            "Leung method",
            "two-phase relief",
            "tempered reaction",
            "vapour pressure system",
            "rupture disc reactor",
            "runaway vent sizing",
            "emergency relief",
            "紧急泄放",
            "两相泄放",
            "爆破片面积",
            "失控反应泄放",
            "蒸气压体系",
            "泄放面积",
        ),
        inputs=(
            VOLUME,
            MASS,
            positive("heat_rate", "Heat release of the reaction per mass at the set pressure.", "W/kg", "q_s"),
            positive("peak_heat_rate", "Heat release per mass at the highest pressure.", "W/kg", "q_m"),
            temperature("set_temperature", "Boiling temperature at the set pressure.", "t_s"),
            temperature("peak_temperature", "Boiling temperature at the highest pressure.", "t_m"),
            positive("set_pressure", "Set pressure, absolute.", "bar", "p_s", required=False),
            positive("peak_pressure", "Highest allowed pressure, absolute.", "bar", "p_m", required=False),
            SPECIFIC_HEAT,
            *EVAPORATION,
            MASS_FLUX,
            FLOW_FACTOR,
        ),
        outputs=(
            Output("area", "Flow area of the vent.", "cm**2", "A"),
            Output("diameter", "Diameter of a round vent.", "mm", "d"),
            Output("flow", "Mass flow through the vent.", "kg/s", "w"),
            Output("mass_flux_used", "Mass flow per area.", "kg/(m**2*s)", "G_u"),
            Output("area_without_rise", "Area that keeps the pressure at the set pressure.", "cm**2", "A_0"),
            Output("peak_time", "Time from the opening to the highest pressure.", "s", "θ_p"),
            Output("mass_at_peak", "Mass left at the highest pressure.", "kg", "m_p"),
            Output("overpressure", "Rise over the absolute set pressure.", "%", "x_p"),
        ),
        formulas=(
            "w = m_0·q/{√[V·(h_v/Δv)/m_0] + √[c_L·(T_m − T_s)]}², q = (q_s + q_m)/2",
            "h_v/Δv = T·p_T, G = F·(h_v/Δv)/√(c_L·T_s)",
            "A = w/G, d = √(4·A/π)",
            "m_p = √[w·V·(h_v/Δv)/q], θ_p = (m_0 − m_p)/w",
        ),
        assumptions=(
            (
                "The content is a uniform mixture of liquid and vapour, and this mixture leaves through the vent. "
                "This is on the safe side for most vessels."
            ),
            (
                "The boiling takes up the heat (tempered reaction): the pressure is the vapour pressure at the "
                "temperature."
            ),
            "Constant heat release at the mean of both values, constant properties and constant flow.",
        ),
        limitations=(
            "For an overpressure of up to 50 % of the absolute set pressure, as the source says.",
            "Not for reactions that make gas: use the vent for gassy reactions.",
            (
                "The heat release must be that of the runaway in a large vessel, from an adiabatic test and corrected "
                "for the thermal inertia of the test cell."
            ),
            (
                "The equilibrium rate model is an estimate of the flow; the source halves the result of a rigorous "
                "calculation as a margin. Ask a specialist for the final size."
            ),
        ),
        sources=(
            RELIEF_REVIEW,
            own(
                "Balance of a vented vessel",
                "The highest temperature follows from the balances of mass and heat with constant flow, which gives the printed equation.",
            ),
        ),
        related=(
            "mechanical/U-8202",
            "mechanical/U-8203",
            "mechanical/U-8205",
            "mechanical/U-8101",
        ),
        formula=_formula,
    )
)
