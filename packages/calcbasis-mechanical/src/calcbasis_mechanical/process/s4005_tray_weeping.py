"""mechanical/S-4005 — weep point of a sieve tray."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import NPTEL_TRAY, positive

CALC_ID = "mechanical/S-4005"


def _formula(v, ctx):
    least = (v["weep_constant"] - 0.9 * (25.4 - v["hole_diameter"])) / math.sqrt(v["vapor_density"])
    flow = least * v["hole_area"]
    actual = v["vapor_flow"] / 3600.0 / v["hole_area"]
    if actual <= least:
        ctx.warn("weeping", "Liquid runs through the holes at this flow; less hole area or more vapour is needed.")
    return {
        "weep_velocity": least,
        "hole_velocity": actual,
        "weep_flow": flow * 3600.0,
        "velocity_ratio": actual / least,
        "turndown": least / actual,
        "maximum_hole_area": v["vapor_flow"] / 3600.0 / least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Weep point of a sieve tray",
        version="1.0.0",
        summary=(
            "Least vapour velocity in the holes at which a sieve tray still holds its liquid. Compared with the "
            "velocity at the lowest load, with the vapour flow at which weeping starts and the largest hole area "
            "that avoids it."
        ),
        keywords=(
            "weeping sieve tray",
            "weep point",
            "minimum vapor velocity tray",
            "tray turndown",
            "hole velocity",
            "tray lower operating limit",
            "漏液点",
            "漏液气速",
            "筛板漏液",
            "操作下限",
            "操作弹性",
            "孔速",
        ),
        inputs=(
            positive("vapor_flow", "Vapour flow at the lowest load.", "m**3/h", "Q_v"),
            positive("vapor_density", "Density of the vapour on the tray.", "kg/m**3", "ρ_v"),
            positive("hole_area", "Area of all holes of the tray.", "m**2", "A_h"),
            Param(
                "hole_diameter",
                "Diameter of the holes.",
                unit="mm",
                symbol="d_h",
                hard_min=2.0,
                hard_max=25.4,
            ),
            positive(
                "weep_constant",
                "Constant from the weep-point chart for the depth of clear liquid, weir plus crest. Examples: 30.2 "
                "at 55 mm, 30.3 at 62 mm.",
                "1",
                "K_2",
                required=False,
                default=30.2,
                default_reason="about 55 mm of clear liquid",
                hard_max=40.0,
            ),
        ),
        checks=(
            Check(
                "constant_too_small",
                "hard",
                "The weep constant must exceed 0.9 times (25.4 mm less the hole diameter)",
                lambda v: v["weep_constant"] > 0.9 * (25.4 - v["hole_diameter"]),
                hint="Read the constant again from the weep-point chart; it is near 30 for usual trays.",
            ),
        ),
        outputs=(
            Output("weep_velocity", "Hole velocity at which weeping starts.", "m/s", "u_w"),
            Output("hole_velocity", "Hole velocity at the given flow.", "m/s", "u_h"),
            Output("velocity_ratio", "Hole velocity over the weep velocity; above 1 is safe.", "1", "x_w"),
            Output("weep_flow", "Vapour flow at which weeping starts.", "m**3/h", "Q_w"),
            Output("turndown", "Share of the given flow at which weeping starts.", "1", "x_T"),
            Output("maximum_hole_area", "Largest hole area without weeping at the given flow.", "m**2", "A_h,max"),
        ),
        formulas=(
            "u_w = [K_2 − 0.9·(25.4 − d_h)]/√ρ_v, d_h in mm, ρ_v in kg/m³, u_w in m/s",
            "u_h = Q_v/A_h, x_w = u_h/u_w",
            "Q_w = u_w·A_h, x_T = Q_w/Q_v",
            "A_h,max = Q_v/u_w",
        ),
        assumptions=(("Sieve tray with round holes, level, and the depth of liquid for which the constant was read."),),
        limitations=(
            ("Weeping starts gradually; a small amount does little harm to the separation."),
            ("Valve trays close at low load and have limits from the maker."),
            ("The formula gives nothing useful for a constant below 0.9·(25.4 − d_h)."),
        ),
        sources=(NPTEL_TRAY,),
        related=(
            "mechanical/S-4004",
            "mechanical/S-4001",
            "mechanical/S-4003",
        ),
        formula=_formula,
    )
)
