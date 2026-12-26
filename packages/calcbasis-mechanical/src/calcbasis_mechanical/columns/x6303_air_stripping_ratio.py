"""mechanical/X-6303 — air to water ratio of a stripper."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import one_of, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-6303"


STRIPPING = own(
    "Balance and transfer units of a stripper with a straight equilibrium line",
    "Derived from the balance of the substance and Henry's law on concentrations.",
)


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "air_flow", "stripping_factor")
    start, end, henry = v["inlet_concentration"], v["outlet_concentration"], v["henry_constant"]
    if end >= start:
        raise value_error(CALC_ID, "the water must lose the substance.", "outlet_concentration is the lower one.")
    removed = 1.0 - end / start
    ratio = v["air_flow"] / v["water_flow"] if name == "air_flow" else v["stripping_factor"] / henry
    factor = henry * ratio
    if factor <= removed * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the air flow is not above the least one, a ratio of {removed / henry:.4g} to the water.",
            "Give more air: the closer to the least ratio, the higher the tower.",
        )
    if abs(factor - 1.0) < 1e-6:
        stages = units = start / end - 1.0
    else:
        log = math.log(start / end * (1.0 - 1.0 / factor) + 1.0 / factor)
        stages, units = log / math.log(factor), factor / (factor - 1.0) * log
    if factor < 1.0:
        ctx.warn("weak", "A stripping factor below 1 needs a very high tower for a small change of the outlet.")
    return {
        "minimum_ratio": removed / henry,
        "air_ratio": ratio,
        "air_flow_used": ratio * v["water_flow"],
        "stripping_factor_used": factor,
        "minimum_factor": removed,
        "ideal_stages": stages,
        "transfer_units": units,
        "exhaust_concentration": (start - end) / ratio * 1000.0,
        "mass_rate": v["water_flow"] * (start - end) / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Air stripping of water: least air to water ratio, stripping factor and transfer units",
        version="1.0.0",
        summary=(
            "Least air flow that can strip a volatile substance from water in a countercurrent tower, the "
            "stripping factor at the chosen flow, the ideal stages and transfer units, and the content of the "
            "exhaust air."
        ),
        keywords=(
            "air stripping tower",
            "air to water ratio",
            "stripping factor VOC",
            "minimum air water ratio",
            "groundwater remediation stripper",
            "removal of volatile organics from water",
            "degasser air flow",
            "吹脱塔",
            "气水比",
            "最小气水比",
            "解吸因子",
            "挥发性有机物吹脱",
            "氨氮吹脱",
            "地下水修复",
        ),
        inputs=(
            positive("water_flow", "Volume flow of the water.", "m**3/h", "L"),
            positive("inlet_concentration", "Concentration in the water at the inlet.", "mg/L", "c_1"),
            positive("outlet_concentration", "Concentration in the water wanted at the outlet.", "mg/L", "c_2"),
            positive(
                "henry_constant",
                "Henry constant as concentration in air over concentration in water, at the temperature of the water.",
                "1",
                "H",
            ),
            positive(
                "air_flow",
                "Volume flow of the air at the temperature and pressure of the tower.",
                "m**3/h",
                "G",
                required=False,
            ),
            positive(
                "stripping_factor",
                "Stripping factor H·G/L to be used instead of an air flow.",
                "1",
                "S",
                required=False,
            ),
        ),
        outputs=(
            Output("minimum_ratio", "Least air flow over water flow.", "1", "r_min"),
            Output("air_ratio", "Air flow over water flow used.", "1", "r"),
            Output("air_flow_used", "Air flow used.", "m**3/h", "G_u"),
            Output("stripping_factor_used", "Stripping factor.", "1", "S_u"),
            Output(
                "minimum_factor", "Stripping factor at the least air flow, equal to the removed share.", "1", "S_min"
            ),
            Output("ideal_stages", "Ideal stages.", "1", "N"),
            Output("transfer_units", "Overall transfer units of the water.", "1", "N_OL"),
            Output("exhaust_concentration", "Concentration in the exhaust air.", "mg/m**3", "c_G"),
            Output("mass_rate", "Mass stripped.", "kg/h", "m"),
        ),
        formulas=(
            "r_min = (c_1 − c_2)/(H·c_1), S_min = H·r_min",
            "r = G/L or S/H, S_u = H·r, G_u = r·L",
            "N = ln[c_1/c_2·(1 − 1/S_u) + 1/S_u]/ln S_u",
            "N_OL = S_u/(S_u − 1)·ln[c_1/c_2·(1 − 1/S_u) + 1/S_u]",
            "for S_u = 1: N = N_OL = c_1/c_2 − 1",
            "c_G = (c_1 − c_2)/r, m = L·(c_1 − c_2)",
        ),
        assumptions=(
            "The air enters clean; the substance is dilute and follows Henry; constant temperature.",
            "Water and air flow against each other without mixing back.",
        ),
        limitations=(
            "The Henry constant falls by about half when the water is 10 to 15 K colder: use the coldest water.",
            "Ammonia strips only as free NH₃: raise the pH, and enter the constant times the free share.",
            "The exhaust air can need treatment of its own.",
            (
                "Iron and hardness foul the packing. Tray strippers and basins with bubbles do not reach pure "
                "counterflow."
            ),
        ),
        sources=(STRIPPING,),
        related=(
            "mechanical/X-1502",
            "mechanical/S-4107",
            "mechanical/S-4108",
            "mechanical/X-5007",
        ),
        formula=_formula,
    )
)
