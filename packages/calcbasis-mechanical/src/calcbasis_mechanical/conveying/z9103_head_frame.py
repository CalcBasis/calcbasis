"""mechanical/Z-9103 — forces on the head frame or drive frame of a belt conveyor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FRAME_BALANCE, FRAME_LOADS, G

CALC_ID = "mechanical/Z-9103"


def _formula(v, ctx):
    up, low = math.radians(v["carry_angle"]), math.radians(v["return_angle"])
    boost, first, second = v["dynamic_factor"], v["carry_tension"], v["return_tension"]
    pull = boost * (first * math.cos(up) + second * math.cos(low))
    down = boost * (first * math.sin(up) + second * math.sin(low) + v["pulley_mass"] * G / 1000.0)
    own = v["frame_mass"] * G / 1000.0
    feet, place = v["foot_distance"], v["axis_position"]
    tilt = pull * v["axis_height"] / feet
    front = (down * place / feet - tilt + own / 2.0) / 2.0
    rear = (down * (feet - place) / feet + tilt + own / 2.0) / 2.0
    worst = min(front, rear)
    if worst < 0.0:
        ctx.warn("uplift", "A foot is pulled up: the anchor bolts must hold it down.")
    return {
        "horizontal_force": pull,
        "vertical_force": down,
        "pulley_resultant": math.hypot(pull, down),
        "rear_foot": rear,
        "front_foot": front,
        "foot_shear": pull / 2.0,
        "needed_ballast": max(0.0, -4.0 * worst / G),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Forces on the head frame or drive frame of a belt conveyor",
        version="1.0.0",
        summary="Horizontal and vertical pull of the belt and weight of the pulley on a two sided frame, with the dynamic factor of IS 11592, and the forces at its front and rear feet with uplift.",
        keywords=(
            "head frame",
            "drive frame",
            "pulley support",
            "anchor bolt uplift",
            "base reaction",
            "头架",
            "驱动架",
            "滚筒支架",
            "地脚螺栓",
            "上拔力",
        ),
        inputs=(
            Param(
                "carry_tension",
                "Belt tension of the upper strand at the pulley.",
                unit="kN",
                symbol="T_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "return_tension",
                "Belt tension of the lower strand at the pulley.",
                unit="kN",
                symbol="T_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "carry_angle",
                "Slope at which the upper strand rises to the pulley.",
                unit="deg",
                symbol="δ_1",
                hard_min=-90.0,
                hard_max=90.0,
            ),
            Param(
                "return_angle",
                "Slope at which the lower strand rises to the pulley.",
                unit="deg",
                symbol="δ_2",
                hard_min=-90.0,
                hard_max=90.0,
            ),
            Param(
                "pulley_mass",
                "Mass of the pulley with shaft and bearings.",
                unit="kg",
                symbol="m_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dynamic_factor",
                "Factor on tension and pulley weight.",
                symbol="φ_d",
                required=False,
                default=1.25,
                default_reason="IS 11592:2000, clause 8.14.8.1 c",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "frame_mass",
                "Mass of the frame with its fixed equipment, centred between the feet.",
                unit="kg",
                symbol="m_f",
                hard_min=0.0,
            ),
            Param(
                "axis_height",
                "Height of the pulley axis above the feet.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "foot_distance",
                "Distance between front and rear feet.",
                unit="m",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axis_position",
                "Horizontal distance of the pulley axis in front of the rear feet, which face the tail.",
                unit="m",
                symbol="x",
                hard_min=-50.0,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("horizontal_force", "Horizontal pull towards the tail.", "kN", "H"),
            Output("vertical_force", "Vertical force of belt and pulley, down positive.", "kN", "V"),
            Output("pulley_resultant", "Resultant of both.", "kN", "F_R"),
            Output("rear_foot", "Force under one rear foot; negative is uplift.", "kN", "N_r"),
            Output("front_foot", "Force under one front foot; negative is uplift.", "kN", "N_f"),
            Output("foot_shear", "Horizontal force of one side of the frame.", "kN", "H_s"),
            Output("needed_ballast", "Mass, centred between the feet, that would remove the uplift.", "t", "m_b"),
        ),
        formulas=(
            "H = φ_d·(T_1·cos δ_1 + T_2·cos δ_2), V = φ_d·(T_1·sin δ_1 + T_2·sin δ_2 + m_p·g)",
            "N_f = (V·x/a − H·h/a + m_f·g/2)/2",
            "N_r = (V·(a − x)/a + H·h/a + m_f·g/2)/2",
        ),
        assumptions=(
            "Both sides of the frame carry the same load, and each side has two feet.",
            "The pulley stands at the end where the belt turns back, so both strands pull towards the tail.",
        ),
        limitations=(
            "The torque of a drive that stands on the same frame stays inside the frame. A drive beside it does not: add its reaction.",
            "Take the tensions of the worst case, mostly starting. The frame itself and its bracing need their own check.",
        ),
        sources=(
            FRAME_LOADS,
            FRAME_BALANCE,
        ),
        related=(
            "mechanical/Z-2106",
            "mechanical/Z-3001",
            "mechanical/Z-9101",
            "mechanical/Z-9104",
        ),
        formula=_formula,
    )
)
