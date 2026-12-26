"""mechanical/U-8202 — vent area of a tempered runaway by the method of Fauske."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, positive, scope_error, temperature
from ._relief import EVAPORATION, FLOW_FACTOR, MASS, RELIEF_REVIEW, SPECIFIC_HEAT, absolute, circle, quotient

CALC_ID = "mechanical/U-8202"


def _formula(v, ctx):
    kelvin = absolute(v["set_temperature"])
    rise = (v["peak_pressure"] - v["set_pressure"]) * 1e5
    if rise <= 0.0:
        raise scope_error(CALC_ID, "the method needs an overpressure.", "Raise peak_pressure above set_pressure.")
    over = v["peak_pressure"] / v["set_pressure"] - 1.0
    if not 0.0999 <= over <= 0.3001:
        ctx.warn("overpressure_range", "The source recommends the method for an overpressure of 10 to 30 %.")
    heat = 1000.0 * v["specific_heat"]
    speed, end = v["temperature_rate"] / 60.0, v["separation_void"]
    out = {"heat_rate": heat * speed, "overpressure": 100.0 * over}
    share = 1.0
    known = v["volume"] is not None and v["liquid_density"] is not None
    if known:
        filled = v["mass"] / (v["volume"] * v["liquid_density"])
        if filled > 1.0:
            raise scope_error(CALC_ID, "the liquid does not fit into the vessel.", "Check volume and liquid_density.")
        out["start_void"] = 1.0 - filled
        share = (end - 1.0 + filled) / filled
        if share <= 0.0:
            raise scope_error(CALC_ID, "the separation would start at once.", "Size the vent for vapour alone.")
    elif end < 1.0:
        raise missing(CALC_ID, "a separation needs volume and liquid_density.", "Give both.")
    area = v["mass"] * speed * share / (2.0 * v["flow_factor"] * math.sqrt(kelvin / heat) * rise)
    if end < 1.0:
        ratio = quotient(CALC_ID, v, kelvin)
        flux = v["flow_factor"] * ratio / math.sqrt(heat * kelvin)
        left = v["liquid_density"] * (1.0 - end)
        limit = flux * area * ratio / (v["volume"] * left**2)
        out["largest_heat_rate"] = limit
        if heat * speed > limit:
            ctx.warn(
                "still_rising", "The pressure would still rise when the liquid separates: use separation_void = 1."
            )
    return out | {"area": 1e4 * area, "diameter": 1000.0 * circle(area)}


register(
    Calculation(
        id=CALC_ID,
        name="Vent for a runaway reaction that boils: quick estimate by Fauske",
        version="1.0.0",
        summary=(
            "Vent area of a tempered runaway reaction from the speed of the temperature rise at the set pressure "
            "and the overpressure, without the data of evaporation, and a check of the point where liquid and "
            "vapour separate."
        ),
        keywords=(
            "Fauske method",
            "nomograph vent sizing",
            "DIERS short form",
            "self-heat rate at set pressure",
            "two-phase relief estimate",
            "emergency relief",
            "快速估算泄放面积",
            "两相泄放",
            "温升速率",
            "紧急泄放",
            "爆破片",
            "Fauske 法",
        ),
        inputs=(
            MASS,
            positive(
                "temperature_rate",
                "Speed of the temperature rise at the set pressure without cooling and without venting.",
                "delta_degC/min",
                "r_T",
            ),
            temperature("set_temperature", "Boiling temperature at the set pressure.", "t_s"),
            SPECIFIC_HEAT,
            positive("set_pressure", "Set pressure, absolute.", "bar", "p_s"),
            positive("peak_pressure", "Highest allowed pressure, absolute.", "bar", "p_m"),
            FLOW_FACTOR,
            Param(
                "separation_void",
                "Vapour share of the vessel at which liquid and vapour separate and only vapour leaves.",
                unit="1",
                symbol="α_D",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="no separation, on the safe side",
            ),
            positive("volume", "Inner volume of the vessel; needed with a separation.", "m**3", "V", required=False),
            positive(
                "liquid_density", "Density of the liquid; needed with a separation.", "kg/m**3", "ρ_L", required=False
            ),
            *EVAPORATION,
        ),
        outputs=(
            Output("area", "Flow area of the vent.", "cm**2", "A"),
            Output("diameter", "Diameter of a round vent.", "mm", "d"),
            Output("heat_rate", "Heat release per mass at the set pressure.", "W/kg", "q_s"),
            Output("start_void", "Vapour share of the vessel when relief starts.", "1", "α_0"),
            Output("largest_heat_rate", "Heat release up to which the separation may be counted on.", "W/kg", "q_D"),
            Output("overpressure", "Rise over the absolute set pressure.", "%", "x_p"),
        ),
        formulas=(
            "A = m_0·r_T·(α_D − α_0)/[2·F·√(T_s/c_L)·(p_m − p_s)·(1 − α_0)]",
            "α_0 = 1 − m_0/(V·ρ_L), q_s = c_L·r_T",
            "q_D = G·A·(h_v/Δv)/[V·ρ_L²·(1 − α_D)²], G = F·(h_v/Δv)/√(c_L·T_s)",
        ),
        assumptions=(
            (
                "Tempered reaction with a two-phase mixture in the vent until the separation; from then on the vapour "
                "alone carries the heat away."
            ),
            "The flow per area follows the equilibrium rate model.",
        ),
        limitations=(
            (
                "Meant for an overpressure of 10 to 30 % of the absolute set pressure; outside the result comes with "
                "a warning."
            ),
            (
                "An estimate that needs few data: the method of Leung is the better one if heat of evaporation or "
                "vapour pressure are known."
            ),
            "Not for reactions that make gas. The source doubles the area of its example as a margin.",
        ),
        sources=(RELIEF_REVIEW,),
        related=(
            "mechanical/U-8201",
            "mechanical/U-8203",
            "mechanical/U-8103",
        ),
        formula=_formula,
    )
)
