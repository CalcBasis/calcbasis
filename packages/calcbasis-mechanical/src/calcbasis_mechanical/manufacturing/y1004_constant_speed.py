"""mechanical/Y-1004 — constant surface speed with a limit on the spindle."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TOOL_PATH, scope_error, spindle_speed, surface_speed

CALC_ID = "mechanical/Y-1004"


def _formula(v, ctx):
    large, small, speed, top = v["start_diameter"], v["end_diameter"], v["cutting_speed"], v["top_speed"]
    if small >= large:
        raise scope_error(CALC_ID, "the cut must run from the larger to the smaller diameter.", "Swap the diameters.")
    limit = 1000.0 * speed / (math.pi * top)
    change = min(max(limit, small), large)
    first = min(spindle_speed(speed, large), top)
    last = top if small <= limit else spindle_speed(speed, small)
    time = math.pi * (large**2 - change**2) / (4000.0 * speed * v["feed"]) + (change - small) / (2.0 * v["feed"] * top)
    if limit >= large:
        ctx.warn(
            "speed_never_reached", "The spindle is at its limit over the whole cut: the cutting speed is never reached."
        )
    return {
        "limit_diameter": limit,
        "start_speed": first,
        "end_speed": last,
        "end_cutting_speed": surface_speed(last, small),
        "limited_share": 100.0 * (change - small) / (large - small),
        "time": 60.0 * time,
        "fixed_time": 60.0 * (large - small) / (2.0 * v["feed"] * first),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Constant surface speed with a limit on the spindle",
        version="1.0.0",
        summary="Diameter below which a lathe with constant surface speed runs at its top speed, the spindle speeds and cutting speeds at both ends of a facing cut, and the time against a constant spindle speed.",
        keywords=(
            "constant surface speed",
            "G96",
            "G50",
            "spindle speed limit",
            "facing",
            "恒线速",
            "最高转速限制",
            "车端面",
            "速度跌落",
        ),
        inputs=(
            Param(
                "cutting_speed",
                "Cutting speed to hold.",
                unit="m/min",
                symbol="v_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_diameter",
                "Largest diameter of the cut.",
                unit="mm",
                symbol="D_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_diameter",
                "Smallest diameter of the cut; 0 to face to the centre.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
            ),
            Param(
                "top_speed",
                "Highest spindle speed allowed for machine, chuck and work.",
                unit="rpm",
                symbol="n_max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("feed", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("limit_diameter", "Diameter below which the spindle stays at its limit.", "mm", "D_g"),
            Output("start_speed", "Spindle speed at the largest diameter.", "rpm", "n_1"),
            Output("end_speed", "Spindle speed at the smallest diameter.", "rpm", "n_2"),
            Output("end_cutting_speed", "Cutting speed at the smallest diameter.", "m/min", "v_2"),
            Output("limited_share", "Share of the feed path that runs below the wanted cutting speed.", "percent", "s"),
            Output("time", "Time of the cut.", "s", "t"),
            Output("fixed_time", "Time with the first spindle speed all the way.", "s", "t_f"),
        ),
        formulas=(
            "D_g = 1000·v_c/(π·n_max)",
            "n = min(1000·v_c/(π·D), n_max)",
            "t = π·(D_1² − D_g²)/(4000·v_c·f) + (D_g − D_2)/(2·f·n_max)",
        ),
        assumptions=(
            "The spindle follows the diameter without delay.",
            "The feed is per turn, so the tool moves faster as the spindle speeds up.",
        ),
        limitations=(
            "The limit of the spindle must also respect the grip of the chuck, which falls with speed.",
            "Changing the speed of a heavy part takes time and energy that are not counted.",
        ),
        sources=(TOOL_PATH,),
        related=(
            "mechanical/Y-1001",
            "mechanical/Y-2003",
            "mechanical/Y-2002",
        ),
        formula=_formula,
    )
)
