"""mechanical/X-6302 — low-profile tray air stripper."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, value_error
from ._onda import AIR_STRIPPING
from ._stripping import strip_stages

CALC_ID = "mechanical/X-6302"


def _formula(v, ctx):
    start, end = v["inlet_concentration"], v["outlet_concentration"]
    if end >= start:
        raise value_error(CALC_ID, "the water must lose the substance.", "outlet_concentration is the lower one.")
    ratio = v["air_flow"] / v["water_flow"]
    factor = v["henry_constant"] * ratio
    ideal = strip_stages(CALC_ID, start / end, factor)
    real = ideal / v["tray_efficiency"]
    whole = max(1, math.ceil(real - 1e-9))
    if whole > 500:
        raise scope_error(CALC_ID, "more than 500 trays are needed.", "Give more air.")
    working = whole * v["tray_efficiency"]
    if abs(factor - 1.0) < 1e-6:
        left = 1.0 / (1.0 + working)
    elif (working + 1.0) * math.log(max(factor, 1.0)) > 600.0:
        left = 0.0
    else:
        left = (factor - 1.0) / (factor ** (working + 1.0) - 1.0)
    out = {
        "air_ratio": ratio,
        "stripping_factor": factor,
        "ideal_trays": ideal,
        "real_trays": real,
        "whole_trays": whole,
        "real_outlet": start * left,
    }
    if v["air_velocity"] is not None:
        out["tray_area"] = (1.0 + v["downcomer_share"]) * v["air_flow"] / 3600.0 / v["air_velocity"]
    if v["tray_pressure_drop"] is not None:
        out["pressure_drop"] = whole * v["tray_pressure_drop"]
    if whole > 8:
        ctx.warn(
            "many_trays", "More than 8 trays are unusual for a low stripper: give more air or take a packed tower."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Low-profile tray air stripper: trays, air and tray area",
        version="1.0.0",
        summary=(
            "Sieve trays of a low-profile air stripper for the outlet content of the water, with the outlet that "
            "whole trays really give, the area of a tray and the pressure of the blower."
        ),
        keywords=(
            "low profile air stripper",
            "sieve tray air stripper",
            "tray stripper groundwater",
            "number of trays air stripper",
            "shallow tray stripper",
            "低矮式吹脱塔",
            "筛板吹脱塔",
            "多层托盘吹脱",
            "吹脱 塔板数",
        ),
        inputs=(
            positive("water_flow", "Water flow.", "m**3/h", "Q_W"),
            positive("air_flow", "Air flow at the state in the stripper.", "m**3/h", "Q_G"),
            positive("inlet_concentration", "Substance in the water at the inlet.", "mg/L", "c_1"),
            positive("outlet_concentration", "Substance in the water wanted at the outlet.", "mg/L", "c_2"),
            positive(
                "henry_constant",
                "Henry constant as concentration in air over concentration in water, at the temperature of the water.",
                "1",
                "H",
            ),
            Param(
                "tray_efficiency",
                "Ideal over real trays.",
                symbol="E",
                default=0.5,
                default_reason="value of the example of the source",
                hard_min=0.02,
                hard_max=1.0,
            ),
            positive(
                "air_velocity", "Air velocity over the active area, from the maker.", "m/s", "u_A", required=False
            ),
            Param(
                "downcomer_share",
                "Allowance for downcomers over the active area.",
                symbol="r_d",
                default=0.2,
                default_reason="value of the example of the source",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("tray_pressure_drop", "Pressure loss of a wet tray, from the maker.", "Pa", "p_t", required=False),
        ),
        outputs=(
            Output("air_ratio", "Air over water.", "1", "r_V"),
            Output("stripping_factor", "Stripping factor.", "1", "S"),
            Output("ideal_trays", "Ideal trays.", "1", "N_I"),
            Output("real_trays", "Real trays, not rounded.", "1", "N_R"),
            Output("whole_trays", "Real trays, rounded up.", "1", "N_W"),
            Output("real_outlet", "Outlet content with the whole trays.", "mg/L", "c_r"),
            Output("tray_area", "Area of a tray with its downcomers.", "m**2", "A_t"),
            Output("pressure_drop", "Pressure loss of all trays.", "Pa", "p_a"),
        ),
        formulas=(
            "r_V = Q_G/Q_W, S = H·r_V",
            "N_I = ln[(c_1/c_2)·(1 − 1/S) + 1/S]/ln S",
            "N_R = N_I/E, N_W = N_R rounded up",
            "c_r = c_1·(S − 1)/(S^(E·N_W + 1) − 1)",
            "A_t = (1 + r_d)·Q_G/u_A",
            "p_a = N_W·p_t",
        ),
        assumptions=(
            "The air enters clean and passes all trays against the water.",
            "The substance is dilute and follows Henry; constant temperature.",
        ),
        limitations=(
            "The efficiency of the trays depends on the substance and the depth of the water: ask the maker.",
            "Too little air lets the water run through the holes; too much carries it along.",
        ),
        sources=(AIR_STRIPPING,),
        related=(
            "mechanical/X-6303",
            "mechanical/X-6301",
            "mechanical/X-6310",
            "mechanical/S-4108",
        ),
        formula=_formula,
    )
)
