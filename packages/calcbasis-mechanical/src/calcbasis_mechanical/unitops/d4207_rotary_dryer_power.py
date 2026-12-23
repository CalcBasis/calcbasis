"""mechanical/D-4207 — power that turns a rotary dryer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import ROTARY_DRYER, positive, scope_error

CALC_ID = "mechanical/D-4207"

FOOT, POUND, HORSEPOWER = 0.3048, 0.45359237, 0.745699872


def _formula(v, ctx):
    d = v["diameter"] / FOOT
    ring = v["ring_diameter"] / FOOT if v["ring_diameter"] is not None else d + 2.0
    if ring < d:
        raise scope_error(CALC_ID, "the riding rings lie outside the shell.", "Check the two diameters.")
    live = v["live_load"] / POUND
    total = live + v["shell_mass"] / POUND
    n = v["speed"]
    lift = n * 4.75 * d * live / 1e5 * HORSEPOWER
    roll = n * (0.1925 * ring + 0.33) * total / 1e5 * HORSEPOWER
    out = {
        "power": lift + roll,
        "lifting_power": lift,
        "rolling_power": roll,
        "torque": (lift + roll) * 60.0 / (2.0 * math.pi * n),
        "ring_diameter_used": ring * FOOT,
        "rotating_mass": total * POUND,
    }
    if v["drive_efficiency"] is not None:
        out["motor_power"] = out["power"] / v["drive_efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rotary dryer: power to turn the shell",
        version="1.0.0",
        summary=(
            "Power that turns the shell of a rotary dryer, from its speed, the material in it and the weight on "
            "the riding rings."
        ),
        keywords=(
            "rotary dryer drive power",
            "rotary drum motor",
            "kiln drive power",
            "riding ring",
            "trunnion",
            "转筒传动功率",
            "回转干燥机电机功率",
            "滚圈",
            "托轮",
            "筒体驱动功率",
        ),
        inputs=(
            positive("speed", "Speed of the shell.", "rpm", "N"),
            positive("diameter", "Diameter of the shell.", "m", "D"),
            positive("live_load", "Moist material in the shell, from mechanical/D-4205.", "kg", "m_l"),
            positive(
                "shell_mass",
                "Mass that turns without the material: shell, flights, rings, gear and insulation.",
                "kg",
                "m_t",
            ),
            positive(
                "ring_diameter",
                "Diameter of the riding rings. Without it the shell and 0.61 m are taken.",
                "m",
                "D_r",
                required=False,
            ),
            positive(
                "drive_efficiency",
                "Efficiency of motor and gear, for the motor power.",
                "1",
                "η_d",
                required=False,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("power", "Power at the shell.", "kW", "P"),
            Output("motor_power", "Power that the motor draws.", "kW", "P_e"),
            Output("lifting_power", "Part that lifts the material.", "kW", "P_l"),
            Output("rolling_power", "Part that overcomes the friction of the rings and rollers.", "kW", "P_r"),
            Output("torque", "Torque at the shell.", "kN*m", "T"),
            Output("ring_diameter_used", "Diameter of the riding rings.", "m", "D_g"),
            Output("rotating_mass", "All mass that turns.", "kg", "m_g"),
        ),
        formulas=(
            "P_l = 0.7457·N·4.75·δ·w_l/100000",
            "P_r = 0.7457·N·(0.1925·δ_r + 0.33)·w_g/100000",
            "δ = D/0.3048, δ_r = D_g/0.3048 in ft, w_l = m_l/0.45359, w_g = m_g/0.45359 in lb",
            "m_g = m_l + m_t, D_g = D_r or D + 0.6096",
            "P = P_l + P_r, P_e = P/η_d, T = 60·P/(2·π·N)",
        ),
        assumptions=(("The shell has lifting flights and runs on rings and rollers with ordinary bearings."),),
        limitations=(
            ("The start with a full shell needs more torque than the steady run; leave a margin for the motor."),
            ("The relation is a rule of a handbook as quoted by the course; the handbook itself was not read."),
        ),
        sources=(ROTARY_DRYER,),
        related=(
            "mechanical/D-4205",
            "mechanical/D-4206",
            "mechanical/D-4204",
            "mechanical/D-4109",
        ),
        formula=_formula,
    )
)
