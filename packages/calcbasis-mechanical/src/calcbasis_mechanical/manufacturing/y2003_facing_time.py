"""mechanical/Y-2003 — facing and parting time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, scope_error, spindle_speed, surface_speed

CALC_ID = "mechanical/Y-2003"


def _formula(v, ctx):
    d1, d2, vc, f, limit = (
        v[k] for k in ("start_diameter", "end_diameter", "cutting_speed", "feed_per_turn", "highest_speed")
    )
    if d2 >= d1:
        raise scope_error(CALC_ID, "the cut must end at a smaller diameter than it starts.", "Swap the diameters.")
    border = spindle_speed(vc, limit)  # the relation is the same with speed and diameter swapped
    n1 = min(spindle_speed(vc, d1), limit)
    if border >= d1:
        ctx.warn(
            "speed_limited", "The spindle runs at its highest speed all the time; the cutting speed is not reached."
        )
    middle = min(d1, max(d2, border))
    steady = ((d1 - d2) / 2.0 + v["approach"]) / (f * n1)
    follow = (
        v["approach"] / (f * n1)
        + math.pi * (d1 - middle) * (d1 + middle) / (4000.0 * f * vc)
        + (middle - d2) / (2.0 * f * limit)
    )
    return {
        "start_spindle_speed": n1,
        "limit_diameter": border,
        "time_constant_rpm": steady,
        "time_constant_speed": follow,
        "saving": max(0.0, 1.0 - follow / steady),
        "end_cutting_speed": vc if border <= d2 else surface_speed(limit, d2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Facing and parting time",
        version="1.0.0",
        summary="Time for facing, grooving or parting at a constant spindle speed and at a constant cutting speed with the speed limit of the machine, with the diameter where the limit is reached.",
        keywords=(
            "facing time",
            "parting time",
            "cut off time",
            "constant surface speed facing",
            "grooving time",
            "车端面时间",
            "切断时间",
            "恒线速车端面",
            "切槽时间",
        ),
        inputs=(
            Param(
                "start_diameter",
                "Diameter where the cut starts.",
                unit="mm",
                symbol="D_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_diameter",
                "Diameter where it ends; 0 for a cut to the centre.",
                unit="mm",
                symbol="D_2",
                required=False,
                default=0.0,
                default_reason="cut to the centre",
                hard_min=0.0,
            ),
            Param(
                "approach",
                "Radial distance before the cut that is run at feed speed.",
                unit="mm",
                symbol="L_a",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param("feed_per_turn", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "cutting_speed",
                "Cutting speed at the start diameter.",
                unit="m/min",
                symbol="v_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "highest_speed",
                "Highest spindle speed allowed.",
                unit="rpm",
                symbol="n_max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("start_spindle_speed", "Spindle speed at the start diameter.", "rpm", "n_1"),
            Output("limit_diameter", "Diameter below which the spindle runs at its highest speed.", "mm", "D_g"),
            Output("time_constant_rpm", "Time at the spindle speed of the start diameter.", "min", "t_n"),
            Output(
                "time_constant_speed", "Time at a constant cutting speed as far as the spindle allows.", "min", "t_v"
            ),
            Output("saving", "Share of time saved by the constant cutting speed.", "1", "s"),
            Output(
                "end_cutting_speed",
                "Cutting speed at the end diameter with constant cutting speed control.",
                "m/min",
                "v_2",
            ),
        ),
        formulas=(
            "n_1 = min(1000·v_c/(π·D_1); n_max)",
            "D_g = 1000·v_c/(π·n_max)",
            "t_n = [(D_1 − D_2)/2 + L_a]/(f·n_1)",
            "t_v = L_a/(f·n_1) + π·(D_1² − D_m²)/(4000·f·v_c) + (D_m − D_2)/(2·f·n_max)",
            "D_m = min(D_1; max(D_2; D_g))",
            "s = 1 − t_v/t_n",
        ),
        assumptions=(
            "The spindle follows the diameter without delay.",
            "The feed per turn is constant, so the feed rate rises with the spindle speed.",
        ),
        limitations=(
            "A real spindle needs time to speed up; short cuts save less than shown.",
            "Set the speed limit for the chuck and the balance of the work, not for the machine alone.",
        ),
        sources=(MOTION,),
        related=(
            "mechanical/Y-1001",
            "mechanical/Y-2002",
        ),
        formula=_formula,
    )
)
