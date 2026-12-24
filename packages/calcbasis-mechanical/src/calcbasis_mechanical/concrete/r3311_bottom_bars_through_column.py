"""mechanical/R-3311 — Bottom bars through a column against collapse (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    BARS,
    SCOPE,
    STEEL,
    gb50010,
)

CALC_ID = "mechanical/R-3311"


def _formula(v, ctx):
    place, fy = v["place"], STEEL[v["steel"]][1]
    bar = math.pi * v["bar_diameter"] ** 2 / 4.0
    share_x = 0.5 if place != "interior" else 1.0
    share_y = 0.5 if place == "corner" else 1.0
    tendons = share_x * v["tendon_area_x"] + share_y * v["tendon_area_y"]
    if tendons and v["design_strength"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: tendons need design_strength.",
            hint="Bonded tendons: f_py. Unbonded ones: σ_pu from mechanical/R-7102.",
        )
    held = tendons * (v["design_strength"] or 0.0) / 1e3
    bars = (share_x * v["bars_x"] + share_y * v["bars_y"]) * bar
    strength = bars * fy / 1e3 + held
    needed = max(v["force"] - held, 0.0) * 1e3 / fy
    each = needed / (2.0 * bar)
    if strength < v["force"] * (1.0 - 1e-9):
        ctx.warn("too_little_steel", f"The bars through the column must count with at least {needed:.4g} mm².")
    result = {
        "strength": strength,
        "needed_area": needed,
        "counted_area": bars,
        "utilization": 100.0 * v["force"] / strength,
        "bars_x_needed": float(math.ceil(each / share_x - 1e-9)),
        "bars_y_needed": float(math.ceil(each / share_y - 1e-9)),
        "tendon_share": held,
    }
    if v["thickness"] is not None and v["anchorage_length"] is not None:
        result["splice_distance"] = max(v["anchorage_length"], 2.0 * v["thickness"])
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bottom bars through a column against collapse (GB/T 50010)",
        version="1.0.0",
        summary="Bottom bars and tendons that pass through a column and hold a flat slab after punching: area that is needed, to GB/T 50010, 11.9.6.",
        keywords=(
            "progressive collapse",
            "integrity reinforcement",
            "flat slab",
            "bottom bars",
            "punching failure",
            "GB/T 50010",
            "防连续倒塌",
            "板柱结构",
            "贯通钢筋",
            "板底钢筋",
            "柱上板带",
        ),
        inputs=(
            positive(
                "force",
                "Force from this floor into the column: dead load and the part of the live load that counts with an earthquake, as a design value.",
                "kN",
                "N_G",
            ),
            Param(
                "place",
                "Place of the column. At an edge the x bars, at a corner all bars end at the far side of the column and count half.",
                kind="choice",
                choices=("interior", "edge", "corner"),
            ),
            BARS,
            positive("bar_diameter", "Diameter of the bottom bars.", "mm", "d"),
            Param(
                "bars_x",
                "Bottom bars through the column at right angles to the edge.",
                whole=True,
                unit="1",
                symbol="n_x",
                hard_min=1,
            ),
            Param(
                "bars_y",
                "Bottom bars through the column along the edge.",
                whole=True,
                unit="1",
                symbol="n_y",
                hard_min=1,
            ),
            zero("tendon_area_x", "Tendons through the column in the x direction.", "mm**2", "A_px", "no tendons"),
            zero("tendon_area_y", "Tendons through the column in the y direction.", "mm**2", "A_py", "no tendons"),
            positive(
                "design_strength", "Design strength of the tendons, or σ_pu if they are unbonded.", "MPa", "f_py", False
            ),
            positive("thickness", "Thickness of the slab, for the place of the laps.", "mm", "h", False),
            positive(
                "anchorage_length", "Seismic anchorage length of the bars (mechanical/R-6403).", "mm", "l_aE", False
            ),
        ),
        outputs=(
            Output("strength", "Force that bars and tendons can hold.", "kN", "N_u"),
            Output("needed_area", "Area of bars that must count.", "mm**2", "A_n"),
            Output("counted_area", "Area of your bars that counts.", "mm**2", "A_s"),
            Output("utilization", "Force over strength.", "percent", "η"),
            Output("bars_x_needed", "Bars in x if both directions share the force evenly.", "1", "m_x"),
            Output("bars_y_needed", "The same in y.", "1", "m_y"),
            Output("tendon_share", "Part of the tendons.", "kN", "N_p"),
            Output("splice_distance", "Laps must lie further from the column face than this.", "mm", "l_s"),
        ),
        formulas=(
            "N_u = f_y·A_s + N_p ≥ N_G",
            "A_s = (k_x·n_x + k_y·n_y)·π·d²/4, N_p = f_py·(k_x·A_px + k_y·A_py)",
            "Inner column: k_x = k_y = 1. Edge: k_x = 0.5, k_y = 1. Corner: k_x = k_y = 0.5",
            "A_n = (N_G − N_p)/f_y",
            "m_x = A_n/(2·k_x·π·d²/4), m_y = A_n/(2·k_y·π·d²/4), rounded up",
            "η = N_G/N_u, l_s = max(l_aE, 2·h)",
        ),
        assumptions=("The slab hangs on these bars after it has punched through.",),
        limitations=(
            SCOPE,
            "The bars must lie inside the column.",
            "Laps must also stay away from the zone where the bottom of the slab is in tension.",
            "This does not replace the punching check.",
            "The clause is written for earthquake design. EN 1992-1-1, 9.4.1 asks for at least two bottom bars each way through an inner column.",
        ),
        sources=(gb50010("11.9.6", "Bars and tendons through the column."),),
        related=(
            "mechanical/R-3301",
            "mechanical/R-3304",
            "mechanical/R-3303",
        ),
        formula=_formula,
    )
)
