"""mechanical/Z-6505 — power and holdback torque of a bucket elevator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DISCHARGE, ELEVATOR_LIFT, PICK_UP, POWER, G, elevator_code

CALC_ID = "mechanical/Z-6505"


def _formula(v, ctx):
    lift, speed = v["lift"], v["speed"]
    weight = v["flow"] / 3.6 / speed * G / 1000.0
    drive = weight * (lift + PICK_UP[v["discharge"]])
    motor = drive * speed / v["efficiency"]
    lifting = weight * lift * speed
    out = {
        "shaft_power": drive * speed,
        "motor_power": motor,
        "lifting_power": lifting,
        "effective_tension": drive,
        "lifting_share": lifting / motor,
    }
    if v["head_diameter"] is not None:
        out["shaft_speed"] = 60000.0 * speed / (math.pi * v["head_diameter"])
        out["shaft_torque"] = drive * v["head_diameter"] / 2.0
        out["holdback_torque"] = 1.5 * weight * lift * v["head_diameter"] / 2.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Power and holdback torque of a bucket elevator",
        version="1.0.0",
        summary="Head shaft and motor power of a bucket elevator from lift, flow and pick-up in the boot after the Indian code, the torque of the head shaft and of the holdback.",
        keywords=(
            "bucket elevator power",
            "elevator motor",
            "head shaft torque",
            "holdback",
            "斗式提升机功率",
            "提升机电机",
            "头轴扭矩",
            "逆止器",
            "斗提功率",
        ),
        inputs=(
            ELEVATOR_LIFT,
            Param("flow", "Mass flow.", unit="t/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            DISCHARGE,
            Param("speed", "Speed of belt or chain.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "efficiency",
                "Efficiency of gearbox and couplings.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "head_diameter",
                "Pitch diameter of the head pulley or sprocket.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("shaft_power", "Power at the head shaft.", "kW", "P_h"),
            Output("motor_power", "Power of the motor.", "kW", "P_M"),
            Output("lifting_power", "Power to lift the material alone.", "kW", "P_H"),
            Output("effective_tension", "Force of the drive.", "kN", "T_e"),
            Output("lifting_share", "Lifting power over motor power.", "1", "r_P"),
            Output("shaft_speed", "Speed of the head shaft.", "rpm", "n"),
            Output("shaft_torque", "Torque of the head shaft.", "N*m", "M_t"),
            Output(
                "holdback_torque",
                "Torque of the holdback on the head shaft: 1.5 times that of the loaded buckets.",
                "N*m",
                "M_h",
            ),
        ),
        formulas=(
            "m_G = Q/(3.6·V), T_e = m_G·g·(H + H_0)",
            "P_h = T_e·V, P_M = P_h/η, P_H = Q·g·H/3600",
            "n = 60·V/(π·D), M_t = T_e·D/2, M_h = 1.5·m_G·g·H·D/2",
        ),
        assumptions=(
            "The pick-up and the friction of the boot count as 10 m of extra lift for centrifugal and positive discharge, and 3 m for continuous buckets.",
            "The weights of the two empty runs balance each other.",
        ),
        limitations=(
            "Starting with a boot full of material needs more torque.",
            "The next larger standard motor is chosen after this result.",
        ),
        sources=(
            elevator_code(
                "Clauses 8.1 and 9.1",
                "Read for the effective tension and the holdback of 150 percent. The power is printed as T·V/10, which fits neither newtons nor kilograms; force times speed is used here.",
            ),
            POWER,
        ),
        related=(
            "mechanical/Z-6501",
            "mechanical/Z-6503",
            "mechanical/Z-6504",
            "mechanical/Z-1104",
            "mechanical/M-2006",
        ),
        formula=_formula,
    )
)
