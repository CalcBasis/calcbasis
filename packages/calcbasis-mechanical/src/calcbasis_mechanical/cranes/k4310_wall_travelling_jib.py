"""mechanical/K-4310 — jib crane that travels along a wall."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4310"


def _formula(v, ctx):
    load, own = v["load_factor"] * v["load_mass"] * GRAVITY, v["jib_mass"] * GRAVITY
    frame = v["frame_mass"] * GRAVITY
    turn = math.radians(v["jib_angle"])
    out = load * v["reach"] + own * v["jib_center"]
    weight = load + own + frame
    fixed = (load + own) * v["axis_offset"] + frame * v["frame_offset"]
    across = fixed + out * math.cos(turn)
    along = out * math.sin(turn)
    rails, base = v["rail_distance"], v["wheel_base"]
    shift = along / base
    least = 0.5 * weight - out / base
    if least < 0.0:
        ctx.warn("wheel_lifts", "With the jib along the wall, one wheel lifts. A longer wheel base helps.")
    return {
        "weight": weight,
        "cross_moment": across,
        "side_force": across / rails,
        "roller_load": across / (2.0 * rails),
        "first_wheel": 0.5 * weight + shift,
        "second_wheel": 0.5 * weight - shift,
        "largest_wheel": 0.5 * weight + out / base,
        "smallest_wheel": least,
        "largest_roller": (fixed + out) / (2.0 * rails),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wall travelling jib crane: wheel and roller loads",
        version="1.0.0",
        summary="Loads of the two wheels and of the upper and lower side rollers of a jib crane that travels along a wall, for one jib angle and the largest over all angles.",
        keywords=(
            "wall travelling jib crane",
            "wall mounted travelling crane roller load",
            "side roller force wall crane",
            "壁行式悬臂起重机 轮压",
            "壁行吊 水平轮 反力",
            "墙壁起重机 滚轮 载荷",
        ),
        inputs=(
            positive("load_mass", "Mass of load, hoist and trolley.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("reach", "Distance of the hook from the slewing axis of the jib.", "m", "R"),
            Param(
                "jib_angle",
                "Angle of the jib from the line square to the wall.",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="square to the wall",
                hard_min=-90.0,
                hard_max=90.0,
            ),
            optional_zero("jib_mass", "Mass of the jib.", "t", "m_a", "left out"),
            optional_zero("jib_center", "Its center from the slewing axis.", "m", "x_a", "at the axis"),
            optional_zero("frame_mass", "Mass of the travelling frame.", "t", "m_f", "left out"),
            optional_zero(
                "frame_offset", "Its center from the wheel rail, away from the wall.", "m", "e_f", "at the rail"
            ),
            optional_zero(
                "axis_offset", "Slewing axis from the wheel rail, away from the wall.", "m", "e", "at the rail"
            ),
            positive("rail_distance", "Height between upper and lower side rollers.", "m", "h"),
            positive("wheel_base", "Distance of the two wheels along the wall.", "m", "b"),
        ),
        outputs=(
            Output("weight", "Weight of all parts.", "kN", "G"),
            Output("cross_moment", "Moment that pulls the crane off the wall.", "kN*m", "M_x"),
            Output("side_force", "Force of the upper rollers, and of the lower ones the other way.", "kN", "H"),
            Output("roller_load", "Load of one of two rollers.", "kN", "P_H"),
            Output("first_wheel", "Load of the wheel on the side to which the jib points.", "kN", "V_1"),
            Output("second_wheel", "Load of the other wheel.", "kN", "V_2"),
            Output("largest_wheel", "Largest wheel load over all angles.", "kN", "V_max"),
            Output("smallest_wheel", "Smallest wheel load over all angles.", "kN", "V_min"),
            Output("largest_roller", "Largest roller load over all angles.", "kN", "P_max"),
        ),
        formulas=(
            "G = g·(φ·m_Q + m_a + m_f), M = g·(φ·m_Q·R + m_a·x_a)",
            "M_x = M·cos α + g·(φ·m_Q + m_a)·e + g·m_f·e_f",
            "H = M_x/h, P_H = H/2",
            "V_1 = G/2 + M·sin α/b, V_2 = G/2 − M·sin α/b",
            "V_max = G/2 + M/b, V_min = G/2 − M/b, P_max: α = 0",
        ),
        assumptions=(
            "Slewing axis and center of the frame lie midway between the two wheels.",
            "The wheels take only vertical load. Two upper and two lower rollers take the pull off the wall.",
        ),
        limitations=(
            "Braking of the crane with the jib square to the wall twists the frame and adds to the roller loads.",
            "The wall columns get these forces as moving loads. Check them and the rail beams.",
            "Slewing forces and a swinging load are left out.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4305", "mechanical/K-4306", "mechanical/K-4301", "mechanical/K-1201"),
        formula=_formula,
    )
)
