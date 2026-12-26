"""mechanical/Y-6204 — backward extrusion of a can: punch pressure."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CAN_WORK, need, scope_error

CALC_ID = "mechanical/Y-6204"


def _formula(v, ctx):
    big, small = v["billet_diameter"], v["punch_diameter"]
    if small >= big:
        raise scope_error(CALC_ID, "the punch fills the die.", "The punch must leave room for the wall.")
    left = (1.0 - small / big) * (1.0 + small / big)
    share = (small / big) ** 2
    strain = -math.log(left)
    pressure = v["flow_stress"] * strain / (v["efficiency"] * share)
    out = {
        "reduction": 100.0 * share,
        "strain": strain,
        "punch_pressure": pressure,
        "punch_force": pressure * math.pi * small**2 / 4000.0,
        "wall": 0.5 * (big - small),
    }
    if v["billet_height"] is not None or v["bottom_thickness"] is not None:
        need(CALC_ID, v, ("billet_height", "bottom_thickness"), "the height of the can")
        if v["bottom_thickness"] >= v["billet_height"]:
            raise scope_error(CALC_ID, "the bottom is as thick as the billet.", "Check bottom_thickness.")
        out["can_height"] = v["bottom_thickness"] + (v["billet_height"] - v["bottom_thickness"]) / left
    if v["punch_limit"] is not None:
        out["punch_use"] = 100.0 * pressure / v["punch_limit"]
        if pressure > v["punch_limit"] * (1.0 + 1e-9):
            ctx.warn(
                "punch_overloaded", "The punch is loaded past its limit: anneal, lubricate better or extrude in steps."
            )
    if share < 0.2 or share > 0.75:
        ctx.warn(
            "unusual_reduction",
            "Outside a reduction of about 20 to 75 % the pressure climbs steeply above the ideal work.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Backward extrusion of a can: punch pressure",
        version="1.0.0",
        summary="Pressure and force on the punch in backward extrusion of a round can from the work of the reduction and an efficiency, with the height of the can and the check of the punch.",
        keywords=(
            "backward extrusion",
            "can extrusion",
            "punch pressure",
            "cold extrusion",
            "反挤压",
            "冲头压力",
            "杯形件",
            "冷挤压",
        ),
        inputs=(
            Param(
                "billet_diameter",
                "Diameter of the billet and the die.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "punch_diameter", "Diameter of the punch.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "flow_stress",
                "Mean flow stress over the strain.",
                unit="MPa",
                symbol="σ_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Ideal work over real work.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "billet_height",
                "Height of the billet, for the height of the can.",
                unit="mm",
                symbol="h_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bottom_thickness",
                "Thickness of the bottom.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "punch_limit",
                "Allowable pressure on the punch.",
                unit="MPa",
                symbol="p_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("reduction", "Reduction of the area.", "percent", "r"),
            Output("strain", "True strain of the reduction.", "1", "ε"),
            Output("punch_pressure", "Pressure on the punch.", "MPa", "p"),
            Output("punch_force", "Force on the punch.", "kN", "F"),
            Output("can_height", "Height of the can with its bottom.", "mm", "H"),
            Output("punch_use", "Pressure over the allowable pressure.", "percent", "u_p"),
            Output("wall", "Thickness of the wall.", "mm", "t"),
        ),
        formulas=(
            "r = d²/D², ε = ln(1/(1 − r))",
            "p = σ_f·ε/(η·r)",
            "F = p·π·d²/4",
            "H = s + (h_0 − s)/(1 − r)",
        ),
        assumptions=(
            "Billet and die have the same diameter, and the wall flows back freely along the punch.",
            "All losses are in the efficiency.",
        ),
        limitations=(
            "The efficiency carries friction and extra shear; it must come from a trial with a similar part, often 0.5 to 0.7 for steel.",
            "A thin bottom raises the pressure sharply; stop well above the thickness where that starts.",
        ),
        sources=(CAN_WORK,),
        related=(
            "mechanical/Y-6202",
            "mechanical/Y-6205",
            "mechanical/Y-5404",
        ),
        formula=_formula,
    )
)
