"""mechanical/H-9204 — temperature drop along a heat pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._heatpipe import LATENT, VAPOR_DENSITY, VAPOR_VISCOSITY, WICK_THICKNESS, handbook, vapor_loss, vapor_reynolds

CALC_ID = "mechanical/H-9204"


DROPS = handbook(
    "Sections 3.1.3 and 3.2, equations 3-19 and 3-29",
    "Read for conduction through wall and wick as the main drops, and for the pressure loss of the vapour.",
)
CLAUSIUS = own(
    "Temperature of saturated vapour along its pressure loss",
    "Derived from the equation of Clausius and Clapeyron with the volume of the liquid left out.",
)


def _formula(v, ctx):
    outer = v["outer_diameter"]
    wick = outer - 2.0 * v["wall_thickness"]
    core = wick - 2.0 * v["wick_thickness"]
    if core <= 0.0:
        raise scope_error(CALC_ID, "wall and wick leave no room for the vapour.", "Check the thicknesses.")
    heat, latent, density = v["heat"], v["latent_heat"] * 1000.0, v["vapor_density"]
    evaporator, condenser = v["evaporator_length"] / 1000.0, v["condenser_length"] / 1000.0
    flow, kelvin = v["adiabatic_length"] / 1000.0 + (evaporator + condenser) / 2.0, v["vapor_temperature"] + 273.15
    wall = heat * math.log(outer / wick) / (2.0 * math.pi * v["wall_conductivity"])
    lining = heat * math.log(wick / core) / (2.0 * math.pi * v["wick_conductivity"])
    loss = vapor_loss(heat, flow, core / 2000.0, density, v["vapor_viscosity"] * 1e-6, latent)
    vapor = kelvin * loss / (density * latent)
    if vapor > 0.05 * kelvin:
        raise scope_error(
            CALC_ID, "the vapour loses too much pressure for these equations.", "Take a wider pipe or less heat."
        )
    into, out_of = (wall + lining) / evaporator, (wall + lining) / condenser
    total = into + vapor + out_of
    if vapor_reynolds(heat, core / 1000.0, v["vapor_viscosity"] * 1e-6, latent) > 2300.0:
        ctx.warn("turbulent_vapor", "The vapour flows turbulent: its drop is larger than given here.")
    return {
        "total_drop": total,
        "resistance": total / heat,
        "evaporator_wall_drop": wall / evaporator,
        "evaporator_wick_drop": lining / evaporator,
        "vapor_drop": vapor,
        "condenser_wick_drop": lining / condenser,
        "condenser_wall_drop": wall / condenser,
        "evaporator_temperature": v["vapor_temperature"] + into,
        "condenser_temperature": v["vapor_temperature"] - vapor - out_of,
        "equivalent_conductivity": 4.0 * flow * heat / (math.pi * (outer / 1000.0) ** 2 * total),
        "evaporator_flux": heat / (math.pi * outer / 1000.0 * evaporator),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat pipe: temperature drop, thermal resistance and equivalent conductivity",
        version="1.0.0",
        summary=(
            "Temperature drop from the outside of the evaporator to the outside of the condenser of a heat pipe, "
            "part by part, its thermal resistance and the conductivity a solid bar would need to do the same."
        ),
        keywords=(
            "heat pipe thermal resistance",
            "heat pipe temperature drop",
            "heat pipe effective conductivity",
            "heat pipe conductance",
            "evaporator wick temperature drop",
            "热管热阻",
            "热管温差",
            "热管当量导热系数",
            "热管等效导热",
            "蒸发段温降",
            "冷凝段温降",
        ),
        inputs=(
            positive("heat", "Heat carried.", "W", "Q"),
            positive("outer_diameter", "Outer diameter of the pipe.", "mm", "D"),
            positive("wall_thickness", "Thickness of the wall.", "mm", "s"),
            WICK_THICKNESS,
            positive("evaporator_length", "Length of the evaporator.", "mm", "L_e"),
            Param(
                "adiabatic_length",
                "Length of the part between evaporator and condenser.",
                unit="mm",
                symbol="L_a",
                hard_min=0.0,
                default=0.0,
                default_reason="evaporator and condenser meet",
            ),
            positive("condenser_length", "Length of the condenser.", "mm", "L_c"),
            positive("wall_conductivity", "Conductivity of the wall.", "W/(m*K)", "k_w"),
            positive(
                "wick_conductivity",
                "Effective conductivity of the full wick, from mechanical/H-9203 or a test.",
                "W/(m*K)",
                "k_e",
            ),
            temperature("vapor_temperature", "Temperature of the vapour.", "t_v"),
            LATENT,
            VAPOR_DENSITY,
            VAPOR_VISCOSITY,
        ),
        outputs=(
            Output("total_drop", "Temperature drop from outside to outside.", "K", "ΔT"),
            Output("resistance", "Thermal resistance of the heat pipe.", "K/W", "R"),
            Output("evaporator_wall_drop", "Drop over the wall of the evaporator.", "K", "ΔT_1"),
            Output("evaporator_wick_drop", "Drop over the wick of the evaporator.", "K", "ΔT_2"),
            Output("vapor_drop", "Drop of the vapour along the pipe.", "K", "ΔT_3"),
            Output("condenser_wick_drop", "Drop over the wick of the condenser.", "K", "ΔT_4"),
            Output("condenser_wall_drop", "Drop over the wall of the condenser.", "K", "ΔT_5"),
            Output("evaporator_temperature", "Outside of the evaporator.", "degC", "t_e"),
            Output("condenser_temperature", "Outside of the condenser.", "degC", "t_c"),
            Output(
                "equivalent_conductivity",
                "Conductivity of a solid bar of the same size and effective length.",
                "W/(m*K)",
                "k_q",
            ),
            Output("evaporator_flux", "Heat flux on the outside of the evaporator.", "W/m**2", "q_e"),
        ),
        formulas=(
            "D_w = D − 2·s, D_v = D_w − 2·t_w",
            "ΔT_1 = Q·ln(D/D_w)/(2·π·k_w·L_e), ΔT_2 = Q·ln(D_w/D_v)/(2·π·k_e·L_e)",
            "ΔT_3 = T_v·p_v/(ρ_v·λ), p_v = 128·μ_v·L_f·Q/(π·ρ_v·λ·D_v⁴), L_f = L_a + (L_e + L_c)/2",
            "ΔT_4 = ΔT_2·L_e/L_c, ΔT_5 = ΔT_1·L_e/L_c",
            "ΔT = ΔT_1 + ΔT_2 + ΔT_3 + ΔT_4 + ΔT_5, R = ΔT/Q",
            "t_e = t_v + ΔT_1 + ΔT_2, t_c = t_v − ΔT_3 − ΔT_4 − ΔT_5",
            "k_q = 4·L_f/(π·D²·R)",
        ),
        assumptions=(
            "Heat passes wall and full wick by conduction, with an even flux over evaporator and condenser.",
            "The vapour is saturated: its temperature follows its pressure after Clausius and Clapeyron.",
            "The pipe works below all its limits.",
        ),
        limitations=(
            (
                "The step of temperature where liquid turns to vapour and back is left out; it counts only at very "
                "high heat fluxes and in liquid metal pipes."
            ),
            "A puddle, gas in the condenser or a wick that boils changes the drops.",
            "Heat along the wall itself is left out: it matters for short pipes of copper.",
        ),
        sources=(
            DROPS,
            CLAUSIUS,
        ),
        related=(
            "mechanical/H-9201",
            "mechanical/H-9202",
            "mechanical/H-9203",
            "mechanical/H-1003",
        ),
        formula=_formula,
    )
)
