"""mechanical/Y-5204 — blank holder force in deep drawing."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BASRA_CUP, scope_error

CALC_ID = "mechanical/Y-5204"


def _formula(v, ctx):
    blank, thick = v["blank_diameter"], v["thickness"]
    if blank <= v["punch_diameter"]:
        raise scope_error(CALC_ID, "the blank is not larger than the punch.", "Check the diameters.")
    inner = v["punch_diameter"] + 2.2 * thick + 2.0 * v["die_radius"]
    ring = max(blank**2 - inner**2, 0.0)
    gap = (blank - v["punch_diameter"]) / thick
    needed = gap >= 5.0
    if not needed:
        ctx.warn("no_holder", "The rim is short for its thickness: the cup can be drawn without a blank holder.")
    elif ring == 0.0:
        ctx.warn("nothing_to_hold", "The blank ends on the die radius: there is no flat ring to hold.")
    force = v["holding_factor"] * v["yield_strength"] * math.pi * ring / 1000.0
    out = {
        "holding_force": force,
        "held_area": math.pi / 4.0 * ring / 100.0,
        "holding_pressure": 4.0 * v["holding_factor"] * v["yield_strength"],
        "wall_gap": gap,
        "holder_needed": 1 if needed else 0,
    }
    if v["drawing_force"] is not None:
        out["third_of_draw"] = v["drawing_force"] / 3.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Blank holder force in deep drawing",
        version="1.0.0",
        summary="Force on the blank holder from the yield strength and the ring held at the start, the pressure this means on the sheet, and whether a blank holder is needed at all.",
        keywords=(
            "blank holder force",
            "blankholder",
            "wrinkling",
            "deep drawing",
            "压边力",
            "压边圈",
            "起皱",
            "防皱",
        ),
        inputs=(
            Param(
                "blank_diameter",
                "Diameter of the blank.",
                unit="mm",
                symbol="D_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "punch_diameter",
                "Diameter of the punch.",
                unit="mm",
                symbol="D_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param("die_radius", "Radius of the die edge.", unit="mm", symbol="R_d", hard_min=0.0),
            Param(
                "yield_strength",
                "Yield strength of the sheet.",
                unit="MPa",
                symbol="Y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "holding_factor",
                "Factor on the yield strength in the formula of the source.",
                symbol="c",
                required=False,
                default=0.015,
                default_reason="value of the source",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.2,
            ),
            Param(
                "drawing_force",
                "Punch force, for the rule of one third.",
                unit="kN",
                symbol="F",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("holding_force", "Force on the blank holder.", "kN", "F_h"),
            Output("held_area", "Ring held at the start of the draw.", "cm**2", "A_h"),
            Output("holding_pressure", "Mean pressure on that ring.", "MPa", "p_h"),
            Output("third_of_draw", "One third of the punch force, the quick rule.", "kN", "F_3"),
            Output(
                "wall_gap",
                "Blank diameter less punch diameter over the thickness; below 5 no holder is needed.",
                "1",
                "g",
            ),
            Output("holder_needed", "1 if a blank holder is needed, 0 if not.", "1", "N_h"),
        ),
        formulas=(
            "F_h = c·Y·π·(D_b² − d_h²), d_h = D_p + 2.2·t + 2·R_d",
            "p_h = F_h/A_h, A_h = π/4·(D_b² − d_h²)",
            "g = (D_b − D_p)/t, holder needed for g ≥ 5",
            "F_3 = F/3",
        ),
        assumptions=(
            "Round blank and round punch; the clearance between punch and die is 1.1 times the thickness.",
            "The force stays the same during the draw.",
        ),
        limitations=(
            "The source prints π where the area of a ring has π/4. The result is therefore the force for a pressure of 4·c·Y, about 6 % of the yield strength, on the real ring; the pressure is shown so that it can be compared with other rules.",
            "Too little force gives wrinkles, too much tears the wall: set the final value in the tryout.",
        ),
        sources=(BASRA_CUP,),
        related=(
            "mechanical/Y-5203",
            "mechanical/Y-5207",
            "mechanical/Y-5206",
        ),
        formula=_formula,
    )
)
