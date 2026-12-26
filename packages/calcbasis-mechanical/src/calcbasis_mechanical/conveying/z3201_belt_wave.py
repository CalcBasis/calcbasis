"""mechanical/Z-3201 — stress wave in a conveyor belt."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import WAVES

CALC_ID = "mechanical/Z-3201"


def _formula(v, ctx):
    stiff = v["modulus"] * v["belt_width"]  # N
    carry = v["belt_line_mass"] + v["load_line_mass"] + v["carry_roller_mass"]
    back = v["belt_line_mass"] + v["return_roller_mass"]
    out = {"carry_speed": math.sqrt(stiff / carry), "return_speed": math.sqrt(stiff / back)}
    out["carry_time"] = v["length"] / out["carry_speed"]
    out["return_time"] = v["length"] / out["return_speed"]
    out["loop_time"] = out["carry_time"] + out["return_time"]
    if v["speed_step"] is not None:
        out["carry_step"] = carry * out["carry_speed"] * v["speed_step"] / 1000.0
        out["return_step"] = back * out["return_speed"] * v["speed_step"] / 1000.0
    if v["ramp_time"] is not None:
        out["ramp_ratio"] = v["ramp_time"] / out["loop_time"]
        if out["ramp_ratio"] < 1.0 - 1e-9:
            ctx.warn(
                "short_ramp", "The ramp ends before the first wave has run once around: rigid body sums do not hold."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stress wave in a conveyor belt",
        version="1.0.0",
        summary="Speed of the longitudinal wave in the carrying and return strand, the time it needs along the conveyor, and the jump in tension when the drive changes its speed suddenly.",
        keywords=(
            "belt wave speed",
            "stress wave",
            "dynamic belt tension",
            "longitudinal wave",
            "start-up transient",
            "纵波",
            "波速",
            "应力波",
            "动张力",
            "张力阶跃",
        ),
        inputs=(
            Param(
                "modulus",
                "Elastic modulus of the belt per width.",
                unit="kN/m",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="B", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "belt_line_mass",
                "Mass of the belt per length.",
                unit="kg/m",
                symbol="q_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("load_line_mass", "Mass of the material per length.", unit="kg/m", symbol="q_G", hard_min=0.0),
            Param(
                "carry_roller_mass",
                "Rotating mass of the carrying idlers per length, reduced to the belt.",
                unit="kg/m",
                symbol="q_RO",
                hard_min=0.0,
            ),
            Param(
                "return_roller_mass",
                "Rotating mass of the return idlers per length, reduced to the belt.",
                unit="kg/m",
                symbol="q_RU",
                hard_min=0.0,
            ),
            Param("length", "Length of the conveyor.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "speed_step",
                "Sudden change of the belt speed at the drive.",
                unit="m/s",
                symbol="Δv",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ramp_time",
                "Time of the start or stop ramp.",
                unit="s",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("carry_speed", "Speed of the wave in the carrying strand.", "m/s", "c_o"),
            Output("return_speed", "Speed of the wave in the return strand.", "m/s", "c_u"),
            Output("carry_time", "Time along the carrying strand.", "s", "t_o"),
            Output("return_time", "Time along the return strand.", "s", "t_u"),
            Output("loop_time", "Time once around the belt.", "s", "t_w"),
            Output("carry_step", "Jump in tension in the carrying strand.", "kN", "ΔT_o"),
            Output("return_step", "Jump in tension in the return strand.", "kN", "ΔT_u"),
            Output("ramp_ratio", "Ramp time over the time once around.", "1", "r_T"),
        ),
        formulas=(
            "c = √(E·B/q), q_o = q_B + q_G + q_RO, q_u = q_B + q_RU",
            "t = L/c, t_w = t_o + t_u",
            "dT = q·c·dv",
        ),
        assumptions=(
            "The belt is elastic and carries its load and the rims of the rollers along.",
            "Friction and damping, which weaken the wave, are left out.",
        ),
        limitations=(
            "The sag of the belt between idlers makes the wave slower at low tension.",
            "At pulleys and take-up part of the wave comes back and may add up. Long conveyors need a simulation.",
        ),
        sources=(WAVES,),
        related=(
            "mechanical/Z-3102",
            "mechanical/Z-3106",
            "mechanical/Z-3111",
            "mechanical/Z-3101",
        ),
        formula=_formula,
    )
)
