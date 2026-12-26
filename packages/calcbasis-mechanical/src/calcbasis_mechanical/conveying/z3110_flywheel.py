"""mechanical/Z-3110 — flywheel to lengthen the coasting time of a belt conveyor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FLYWHEEL_COAST, one_of, scope_error

CALC_ID = "mechanical/Z-3110"


def _formula(v, ctx):
    one_of(CALC_ID, v, ("wanted_time", "inertia"))
    mass, speed, drag = v["moving_mass"], v["speed"], v["resistance"]
    omega = v["wheel_speed"] * math.pi / 30.0
    before = mass * speed / drag
    if v["inertia"] is not None:
        inertia = v["inertia"]
        added = inertia * (omega / speed) ** 2 / 1000.0
    else:
        added = drag * v["wanted_time"] / speed - mass
        if added <= 0.0:
            raise scope_error(
                CALC_ID,
                f"the belt already coasts for {before:.4g} s without a flywheel.",
                "Use a brake to stop sooner.",
            )
        inertia = 1000.0 * added * (speed / omega) ** 2
    time = (mass + added) * speed / drag
    out = {
        "time_without": before,
        "coasting_time": time,
        "coasting_distance": speed * time / 2.0,
        "flywheel_inertia": inertia,
        "added_mass": added,
        "stored_energy": inertia * omega**2 / 2000.0,
    }
    if v["disc_diameter"] is not None:
        size = v["disc_diameter"] / 1000.0
        out["disc_mass"] = 8.0 * inertia / size**2
        out["disc_width"] = 1000.0 * out["disc_mass"] / (v["disc_density"] * math.pi * size**2 / 4.0)
        out["rim_speed"] = omega * size / 2.0
    if v["starting_force"] is not None:
        spare = v["starting_force"] - drag
        if spare <= 0.0:
            raise scope_error(CALC_ID, "the starting force does not exceed the resistance.", "Take a stronger drive.")
        out["starting_time_without"] = mass * speed / spare
        out["starting_time"] = (mass + added) * speed / spare
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flywheel to lengthen the coasting time of a belt conveyor",
        version="1.0.0",
        summary="Flywheel inertia on the motor or pulley shaft that gives a belt a wanted coasting time, or the time that a given flywheel gives, with the solid disc for it, its energy and the longer start.",
        keywords=(
            "flywheel",
            "coasting time",
            "run-down time",
            "moment of inertia",
            "trapezoidal chute blocking",
            "飞轮",
            "延长停机时间",
            "惯性停机",
            "转动惯量",
            "自由停机",
        ),
        inputs=(
            Param(
                "moving_mass",
                "Moving mass of the conveyor at the belt without the flywheel, for example from mechanical/Z-3101.",
                unit="t",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Belt speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "resistance",
                "Force that slows the belt with the drive off.",
                unit="kN",
                symbol="F_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wheel_speed",
                "Speed of the shaft with the flywheel.",
                unit="rpm",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_time",
                "Wanted coasting time.",
                unit="s",
                symbol="t_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inertia",
                "Inertia of the flywheel, if it is given.",
                unit="kg*m**2",
                symbol="J",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "disc_diameter",
                "Outer diameter of a solid steel disc.",
                unit="mm",
                symbol="D_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "disc_density",
                "Density of the disc.",
                unit="kg/m**3",
                symbol="ρ_f",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "starting_force",
                "Mean force of the drive at the belt while starting.",
                unit="kN",
                symbol="F_A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("time_without", "Coasting time without the flywheel.", "s", "t_0"),
            Output("coasting_time", "Coasting time with the flywheel.", "s", "t_c"),
            Output("coasting_distance", "Distance while coasting.", "m", "s_c"),
            Output("flywheel_inertia", "Inertia of the flywheel.", "kg*m**2", "J_f"),
            Output("added_mass", "Mass at the belt that the flywheel stands for.", "t", "m_f"),
            Output("stored_energy", "Energy in the flywheel at full speed.", "kJ", "E_f"),
            Output("rim_speed", "Speed at the rim of the disc.", "m/s", "u"),
            Output("disc_width", "Width of the solid disc.", "mm", "b_f"),
            Output("disc_mass", "Mass of the disc.", "kg", "M_f"),
            Output("starting_time", "Starting time with the flywheel.", "s", "t_A"),
            Output("starting_time_without", "Starting time without it.", "s", "t_A0"),
        ),
        formulas=(
            "t_0 = m·v/F_r, t_c = (m + m_f)·v/F_r, s_c = v·t_c/2",
            "m_f = J_f·(π·n/(30·v))²/1000",
            "M_f = 8·J_f/D_f², t_A = (m + m_f)·v/(F_A − F_r)",
        ),
        assumptions=(
            "The resistance stays the same while the belt slows down.",
            "The flywheel stays coupled to the belt when the motor is switched off.",
        ),
        limitations=(
            "The motor must bear the heat of the longer start: ask its maker for the allowed inertia.",
            "The rim stress of the flywheel is not checked here, see mechanical/M-7310.",
            "The drive pulley must pass on the force of the flywheel without slip.",
        ),
        sources=(FLYWHEEL_COAST,),
        related=(
            "mechanical/Z-3101",
            "mechanical/Z-3102",
            "mechanical/Z-3104",
            "mechanical/M-7309",
            "mechanical/M-7310",
        ),
        formula=_formula,
    )
)
