"""mechanical/Y-1001 — cutting speed and spindle speed."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MOTION, SANDVIK, one_of, spindle_speed, surface_speed

CALC_ID = "mechanical/Y-1001"


def _formula(v, ctx):
    limit = v["highest_speed"]
    if one_of(CALC_ID, v, ("cutting_speed", "spindle_speed")) == "cutting_speed":
        wanted, rpm = v["cutting_speed"], spindle_speed(v["cutting_speed"], v["diameter"])
    else:
        wanted, rpm = surface_speed(v["spindle_speed"], v["diameter"]), v["spindle_speed"]
    out = {}
    if limit is not None:
        out["least_diameter"] = spindle_speed(wanted, limit)
        if rpm > limit * (1.0 + 1e-12):
            ctx.warn("speed_limited", "The machine cannot turn that fast; the results hold for its highest speed.")
            rpm = limit
    return {
        "spindle_speed": rpm,
        "cutting_speed": surface_speed(rpm, v["diameter"]),
        "time_per_turn": 60.0 / rpm,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cutting speed and spindle speed",
        version="1.0.0",
        summary="Spindle speed for a wanted cutting speed, or the cutting speed at a given spindle speed, for turning, milling, drilling and grinding, with the highest speed of the machine as a limit.",
        keywords=(
            "cutting speed",
            "spindle speed",
            "surface speed",
            "rpm calculation",
            "sfm to rpm",
            "切削速度",
            "主轴转速",
            "线速度",
            "转速计算",
        ),
        inputs=(
            Param(
                "diameter",
                "Diameter at the cutting edge: of the workpiece in turning, of the tool in milling and drilling.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cutting_speed",
                "Wanted cutting speed. Give this or spindle_speed.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spindle_speed",
                "Spindle speed. Give this or cutting_speed.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "highest_speed",
                "Highest spindle speed of the machine.",
                unit="rpm",
                symbol="n_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("spindle_speed", "Spindle speed, not above the limit of the machine.", "rpm", "n"),
            Output("cutting_speed", "Cutting speed that results.", "m/min", "v_c"),
            Output("time_per_turn", "Time of one turn.", "s", "t_1"),
            Output(
                "least_diameter",
                "Smallest diameter at which the machine still reaches this cutting speed.",
                "mm",
                "D_min",
            ),
        ),
        formulas=(
            "n = 1000·v_c/(π·D)",
            "v_c = π·D·n/1000",
            "t_1 = 60/n",
            "D_min = 1000·v_c/(π·n_max)",
        ),
        assumptions=("The cutting speed is the speed at the largest diameter that cuts.",),
        limitations=(
            "The right cutting speed depends on material and tool; take it from the tool maker's table.",
            "The feed motion is left out; it adds next to nothing except in thread milling and fast helical moves.",
        ),
        sources=(
            MOTION,
            SANDVIK,
        ),
        related=(
            "mechanical/Y-1002",
            "mechanical/Y-1003",
            "mechanical/Y-2003",
            "mechanical/Y-2106",
        ),
        formula=_formula,
    )
)
