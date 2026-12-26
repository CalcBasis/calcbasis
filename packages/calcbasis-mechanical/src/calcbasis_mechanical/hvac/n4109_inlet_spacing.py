"""mechanical/N-4109 — least distance between smoke exhaust inlets."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHANGHAI_88

CALC_ID = "mechanical/N-4109"


def _formula(v, ctx):
    each = v["exhaust_flow"] / v["inlets"]
    out = {"minimum_spacing": 0.9 * math.sqrt(each / 3600.0), "inlet_flow": each}
    if v["inlets"] < 2.0:
        ctx.warn("single_inlet", "There is one inlet only, so there is no distance to keep.")
    if v["spacing"] is not None:
        out["largest_flow"] = 3600.0 * (v["spacing"] / 0.9) ** 2
        if v["spacing"] < out["minimum_spacing"] * (1.0 - 1e-9):
            ctx.warn("too_close", "The inlets are too close together and draw on the same smoke.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least distance between smoke exhaust inlets (DG/J08-88)",
        version="1.0.0",
        summary=(
            "Least clear distance between the edges of two exhaust inlets in one smoke zone after clause 5.2.15 "
            "of the Shanghai standard DG/J08-88-2021, so that they work as separate inlets."
        ),
        keywords=(
            "smoke exhaust inlet spacing",
            "minimum separation of inlets",
            "plugholing",
            "smoke inlets",
            "排烟口间距",
            "排烟口最小边缘距离",
            "排烟口布置",
            "上海防排烟标准",
        ),
        inputs=(
            Param(
                "exhaust_flow",
                "Exhaust flow of the smoke zone, shared evenly by its inlets.",
                unit="m**3/h",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("inlets", "Number of inlets.", symbol="n_i", hard_min=1.0, hard_max=1000.0, whole=True),
            Param(
                "spacing",
                "Clear distance between the inlets, to be checked.",
                unit="m",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("minimum_spacing", "Least distance between the edges.", "m", "S_m"),
            Output("inlet_flow", "Flow of one inlet.", "m**3/h", "V_i"),
            Output("largest_flow", "Largest flow of one inlet at the given distance.", "m**3/h", "V_x"),
        ),
        formulas=(
            "V_i = V/n_i",
            "S_m = 0.9·(V_i/3600)^(1/2)",
            "V_x = 3600·(S/0.9)²",
        ),
        assumptions=("All inlets take the same flow.",),
        limitations=(
            "This is a local standard of Shanghai. GB 51251-2017 has no such rule.",
            ("The inlets must also stay below their largest flow for the depth of the smoke: see mechanical/N-4104."),
        ),
        sources=(SHANGHAI_88,),
        related=(
            "mechanical/N-4104",
            "mechanical/N-4102",
        ),
        formula=_formula,
    )
)
