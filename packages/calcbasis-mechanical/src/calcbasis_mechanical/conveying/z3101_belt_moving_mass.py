"""mechanical/Z-3101 — moving mass of a belt conveyor with its drive."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MOTION, belt_code

CALC_ID = "mechanical/Z-3101"


def _formula(v, ctx):
    material = v["line_load"] * v["length"]
    idlers = v["carrying_idler_mass"] + v["return_idler_mass"]
    empty = (idlers + 2.0 * v["belt_mass"]) * v["length"] + v["pulley_mass"]
    drive = 0.0
    if v["drive_inertia"] > 0.0:
        if v["motor_speed"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: drive_inertia needs motor_speed.", hint="Speed in rpm.")
        drive = v["drive_inertia"] * (v["motor_speed"] * math.pi / 30.0 / v["speed"]) ** 2
    total = empty + material + drive
    return {
        "moving_mass": total,
        "moving_mass_empty": empty + drive,
        "belt_side_mass": empty + material,
        "drive_mass": drive,
        "drive_share": drive / total,
        "stored_energy": total * v["speed"] ** 2 / 2000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Moving mass of a belt conveyor with its drive",
        version="1.0.0",
        summary="Mass of belt, material, idlers, pulleys and the inertia of motor, coupling and gearbox, reduced to the belt, loaded and empty, with the energy stored in it.",
        keywords=(
            "equivalent mass of a conveyor",
            "moment of inertia reduced to the belt",
            "flywheel effect GD2",
            "moving masses",
            "等效质量",
            "转动惯量折算",
            "飞轮矩",
            "运动部分质量",
        ),
        inputs=(
            Param("length", "Length of the conveyor.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed of the belt.", unit="m/s", symbol="V", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "belt_mass",
                "Mass of the belt per metre.",
                unit="kg/m",
                symbol="m_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("line_load", "Material per metre.", unit="kg/m", symbol="m_G", hard_min=0.0),
            Param(
                "carrying_idler_mass",
                "Turning mass of the carrying rollers per metre of conveyor.",
                unit="kg/m",
                symbol="m_c",
                hard_min=0.0,
            ),
            Param("return_idler_mass", "The same for the return rollers.", unit="kg/m", symbol="m_r", hard_min=0.0),
            Param(
                "pulley_mass",
                "Mass of the shells of all pulleys except the drive pulleys, as a mass at the belt.",
                unit="kg",
                symbol="m_p",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "drive_inertia",
                "Moment of inertia of motors, couplings, gearboxes, brake discs and drive pulleys, referred to the motor shaft. It is a quarter of GD² in kg·m².",
                unit="kg*m**2",
                symbol="J",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "motor_speed",
                "Speed of the motor.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("moving_mass", "All moving masses with material.", "kg", "m_eq"),
            Output("moving_mass_empty", "The same without material.", "kg", "m_eq0"),
            Output("belt_side_mass", "Masses moved by the belt, without the drive.", "kg", "m_b"),
            Output("drive_mass", "Drive as a mass at the belt.", "kg", "m_d"),
            Output("drive_share", "Share of the drive.", "1", "s_d"),
            Output("stored_energy", "Energy of motion, loaded.", "kJ", "E_k"),
        ),
        formulas=(
            "m_b = (m_c + m_r + 2·m_B + m_G)·L + m_p",
            "m_d = J·(2π·n/(60·V))²",
            "m_eq = m_b + m_d, s_d = m_d/m_eq, E_k = m_eq·V²/2",
        ),
        assumptions=(
            "The rollers are thin shells, so their mass counts in full at the belt.",
            "The whole length is loaded evenly.",
        ),
        limitations=(
            "The drive often makes a third or more of the total; do not leave it out for starting and stopping.",
            "A quantity GD² printed in N·m² must be divided by 4·g to get the moment of inertia.",
        ),
        sources=(
            belt_code("Clause 8.11.3.2, equations 51, 52 and 54", "Read for the reduction of all masses to the belt."),
            MOTION,
        ),
        related=(
            "mechanical/Z-3102",
            "mechanical/Z-3104",
            "mechanical/Z-3106",
            "mechanical/Z-2101",
            "mechanical/M-7301",
        ),
        formula=_formula,
    )
)
