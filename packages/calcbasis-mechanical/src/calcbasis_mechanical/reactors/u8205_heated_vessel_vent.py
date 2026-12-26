"""mechanical/U-8205 — two-phase vent of a vessel heated from outside."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._relief import (
    EVAPORATION,
    FLOW_FACTOR,
    HEATED_VESSEL,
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

CALC_ID = "mechanical/U-8205"


def _formula(v, ctx):
    ts, tm = absolute(v["set_temperature"]), absolute(v["peak_temperature"])
    if tm < ts:
        raise scope_error(CALC_ID, "the highest temperature is below that at the set pressure.", "Check both.")
    filled = v["mass"] / (v["volume"] * v["liquid_density"])
    if filled > 1.0:
        raise scope_error(CALC_ID, "the liquid does not fit into the vessel.", "Check volume and liquid_density.")
    ratio, power = quotient(CALC_ID, v, (ts + tm) / 2.0), 1000.0 * v["heat_input"]
    flux = flashing_flux(v, ratio, ts)
    boiling = v["volume"] * ratio / v["mass"]
    store = 1000.0 * v["specific_heat"] * (tm - ts)
    steady = power / boiling
    # With x = w/w_0 the rise falls from infinity to zero between x = 0 and 1.
    x = 1.0
    if store > 0.0:
        low, high = -700.0, 0.0
        for _ in range(200):
            z = (low + high) / 2.0
            if boiling * ((-z - 1.0) * math.exp(-z) + 1.0) > store:
                low = z
            else:
                high = z
        x = math.exp((low + high) / 2.0)
    flow, case = steady * x, 1.0
    out = {}
    if v["separation_void"] is not None:
        end = 1.0 - v["separation_void"]
        if end >= filled:
            raise scope_error(CALC_ID, "the separation would start at once.", "Size the vent for vapour alone.")
        # The mass at the peak without separation is x·m_0: a separation helps only if it comes earlier.
        if end > x * filled:
            swell = ratio / v["liquid_density"] * (1.0 / end - 1.0 / filled)
            parted = power * math.log(filled / end) / (swell + store)
            out["area_separation"] = 1e4 * parted / flux
            flow, case = parted, 2.0
        if v["evaporation_heat"] is not None:
            out["steam_flow"] = v["heat_input"] / v["evaporation_heat"]
    return out | {
        "area": 1e4 * flow / flux,
        "diameter": 1000.0 * circle(flow / flux),
        "area_constant_pressure": 1e4 * steady / flux,
        "area_no_separation": 1e4 * steady * x / flux,
        "flow": flow,
        "mass_flux_used": flux,
        "start_void": 1.0 - filled,
        "case": case,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Two-phase vent of a vessel heated from outside, with or without separation",
        version="1.0.0",
        summary=(
            "Vent area of a vessel with boiling liquid that takes up a constant heat, such as a vaporizer or a "
            "jacketed reactor, when a two-phase mixture leaves: at constant pressure, with a pressure rise, and "
            "with a separation of liquid and vapour on the way."
        ),
        keywords=(
            "vaporiser relief",
            "heated vessel two-phase venting",
            "disengagement",
            "level swell vent",
            "external heat input",
            "steam jacket relief",
            "DIERS",
            "加热容器泄放",
            "液面膨胀",
            "气液分离",
            "蒸发器泄放",
            "夹套加热",
            "两相泄放",
        ),
        inputs=(
            VOLUME,
            MASS,
            positive("heat_input", "Heat that the vessel takes up, constant.", "kW", "Q"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
            temperature("set_temperature", "Boiling temperature at the set pressure.", "t_s"),
            temperature("peak_temperature", "Boiling temperature at the highest allowed pressure.", "t_m"),
            SPECIFIC_HEAT,
            *EVAPORATION,
            MASS_FLUX,
            FLOW_FACTOR,
            Param(
                "separation_void",
                "Vapour share of the vessel at which liquid and vapour separate, from a calculation of the level swell or a test.",
                unit="1",
                symbol="α_D",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("area", "Flow area of the vent for the case that applies.", "cm**2", "A"),
            Output("diameter", "Diameter of a round vent.", "mm", "d"),
            Output("area_constant_pressure", "Area that keeps the pressure at the set pressure.", "cm**2", "A_0"),
            Output(
                "area_no_separation", "Area with the pressure rise, two-phase mixture all the time.", "cm**2", "A_1"
            ),
            Output("area_separation", "Area with the pressure rise if liquid and vapour separate.", "cm**2", "A_2"),
            Output("flow", "Mass flow through the vent.", "kg/s", "w"),
            Output("mass_flux_used", "Mass flow per area.", "kg/(m**2*s)", "G_u"),
            Output("start_void", "Vapour share of the vessel when relief starts.", "1", "α_0"),
            Output("case", "1: peak before the separation or no separation, 2: peak at the separation.", "1", "n_c"),
            Output("steam_flow", "Vapour flow that carries the heat away after the separation.", "kg/s", "w_v"),
        ),
        formulas=(
            "w_0 = Q·m_0/[V·(h_v/Δv)]",
            "c_L·(T_m − T_s) = (Q/w_1)·[ln(w_0/w_1) − 1] + (V/m_0)·h_v/Δv",
            "w_2 = Q·ln[(1 − α_0)/(1 − α_D)]/{(h_v/Δv)·(α_D − α_0)/[ρ_L·(1 − α_0)·(1 − α_D)] + c_L·(T_m − T_s)}",
            "A = w/G, G = F·(h_v/Δv)/√(c_L·T_s)",
        ),
        assumptions=(
            (
                "Uniform mixture in the vessel and in the vent until the separation; the pressure is the vapour "
                "pressure at the temperature."
            ),
            "Constant heat input, properties and flow. The mass of the vapour counts as part of the content.",
        ),
        limitations=(
            (
                "The point of the separation is an input: it depends on foaming, viscosity and the shape of the "
                "vessel. Without a reliable value leave it out."
            ),
            "After the separation the vent must still pass the vapour flow: check the area for vapour alone.",
            (
                "Fire on a part of the wall and heat that rises with the temperature difference are taken at their "
                "highest value."
            ),
        ),
        sources=(
            HEATED_VESSEL,
            RELIEF_REVIEW,
        ),
        related=(
            "mechanical/U-8201",
            "mechanical/P-909",
            "mechanical/U-8203",
        ),
        formula=_formula,
    )
)
