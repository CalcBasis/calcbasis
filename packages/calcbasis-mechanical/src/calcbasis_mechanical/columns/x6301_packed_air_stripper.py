"""mechanical/X-6301 — packed tower air stripper."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._billet import gas, liquid
from ._common import positive, value_error
from ._onda import AIR_STRIPPING, REVIEW, material, overall, transfer
from ._stripping import strip_units

CALC_ID = "mechanical/X-6301"


def _formula(v, ctx):
    start, end, henry = v["inlet_concentration"], v["outlet_concentration"], v["henry_constant"]
    if end >= start:
        raise value_error(CALC_ID, "the water must lose the substance.", "outlet_concentration is the lower one.")
    ratio = v["air_flow"] / v["water_flow"]
    factor = henry * ratio
    units = strip_units(CALC_ID, start / end, factor)
    area = math.pi / 4.0 * (v["column_diameter"] / 1000.0) ** 2
    up, down = v["air_flow"] / 3600.0 / area, v["water_flow"] / 3600.0 / area
    parts = transfer(CALC_ID, v, up, down)
    whole, share = overall(parts, henry)
    rate = whole * parts["wetted_area"]
    if factor < 1.0 - 1e-6:
        ctx.warn("weak", "A stripping factor below 1 needs a very high tower for a small change of the outlet.")
    return {
        "stripping_factor": factor,
        "air_ratio": ratio,
        "transfer_units": units,
        "wetted_share": parts["wetted_share"],
        "overall_coefficient": rate,
        "liquid_share": share,
        "transfer_unit": down / rate,
        "packing_height": v["height_factor"] * down / rate * units,
        "water_load": 3600.0 * down,
        "air_velocity": up,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Packed air stripping tower: height from Onda and transfer units",
        version="1.0.0",
        summary=(
            "Height of the packing of a tower that strips a volatile substance from water with air: transfer "
            "units from the balance, height of a unit from the coefficients of Onda, with the loads of the tower."
        ),
        keywords=(
            "packed tower air stripper design",
            "air stripper height",
            "VOC stripping tower packing height",
            "groundwater air stripping design",
            "NTU HTU air stripper",
            "填料吹脱塔设计",
            "吹脱塔 填料高度",
            "地下水 吹脱塔",
            "挥发性有机物 吹脱塔",
        ),
        inputs=(
            positive("water_flow", "Water flow.", "m**3/h", "Q_W"),
            positive("air_flow", "Air flow at the state in the tower.", "m**3/h", "Q_G"),
            positive("inlet_concentration", "Substance in the water at the inlet.", "mg/L", "c_1"),
            positive("outlet_concentration", "Substance in the water wanted at the outlet.", "mg/L", "c_2"),
            positive(
                "henry_constant",
                "Henry constant as concentration in air over concentration in water, at the temperature of the water.",
                "1",
                "H",
            ),
            positive("column_diameter", "Inside diameter of the tower.", "mm", "D"),
            positive(
                "packing_area", "Surface of the dry packing per volume, from the maker.", "1/m", "a", hard_max=2000.0
            ),
            *material(),
            *gas(),
            *liquid(),
            positive("surface_tension", "Surface tension of the water.", "mN/m", "σ"),
            positive("gas_diffusivity", "Diffusion coefficient of the substance in air.", "m**2/s", "D_V"),
            positive("liquid_diffusivity", "Diffusion coefficient of the substance in water.", "m**2/s", "D_L"),
            Param(
                "height_factor",
                "Height built over height computed.",
                symbol="r_Z",
                default=1.0,
                default_reason="no margin",
                hard_min=1.0,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("stripping_factor", "Stripping factor.", "1", "S"),
            Output("air_ratio", "Air over water.", "1", "r_V"),
            Output("transfer_units", "Overall transfer units of the water.", "1", "N_OL"),
            Output("wetted_share", "Wetted over dry surface.", "1", "r_w"),
            Output("overall_coefficient", "Overall coefficient times the wetted surface.", "1/s", "K_a"),
            Output("liquid_share", "Share of the resistance in the water.", "1", "s_L"),
            Output("transfer_unit", "Height of a transfer unit.", "m", "H_OL"),
            Output("packing_height", "Height of the packing.", "m", "Z"),
            Output("water_load", "Water per cross-section.", "m/h", "B"),
            Output("air_velocity", "Air velocity over the empty tower.", "m/s", "u_V"),
        ),
        formulas=(
            "S = H·Q_G/Q_W, r_V = Q_G/Q_W",
            "N_OL = S/(S − 1)·ln[(c_1/c_2)·(1 − 1/S) + 1/S]",
            "r_w, a_w, k_L, k_G as in mechanical/X-4101",
            "K_a = a_w/[1/k_L + 1/(H·k_G)]",
            "H_OL = u_L/K_a, u_L = 4·Q_W/(π·D²)",
            "Z = r_Z·H_OL·N_OL",
        ),
        assumptions=(
            "The air enters clean; the substance is dilute and follows Henry; constant temperature.",
            "Even distribution of water and air.",
        ),
        limitations=(
            "The coefficients scatter by 20 to 30 %: add a margin or test a pilot tower.",
            "Check flooding and pressure loss with mechanical/S-4101 or mechanical/S-4103.",
            "With several substances the one that needs the highest packing decides.",
            "Iron, hardness and growth foul the packing.",
        ),
        sources=(
            AIR_STRIPPING,
            REVIEW,
        ),
        related=(
            "mechanical/X-6303",
            "mechanical/X-4101",
            "mechanical/X-6302",
            "mechanical/X-6310",
            "mechanical/S-4101",
        ),
        formula=_formula,
    )
)
