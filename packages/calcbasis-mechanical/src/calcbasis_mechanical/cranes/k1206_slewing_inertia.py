"""mechanical/K-1206 — moment of inertia of the slewing part of a crane."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DYNAMICS, optional_zero, positive

CALC_ID = "mechanical/K-1206"


def _formula(v, ctx):
    parts = 0.0
    for row in v["parts"]:
        parts += row["mass"] * (row["place"] ** 2 + row["length"] ** 2 / 12.0)
    radius = v["radius"]
    load = v["load_mass"] * radius**2
    speed = v["slewing_speed"] * math.pi / 30.0
    rate = speed / v["time"]
    total = parts + load
    return {
        "parts_inertia": parts,
        "load_inertia": load,
        "total_inertia": total,
        "reduced_mass": parts / radius**2,
        "angular_acceleration": rate,
        "drive_torque": total * rate + v["resistance"],
        "stop_torque": total * rate - v["resistance"],
        "load_force": v["load_mass"] * rate * radius,
        "head_force": total * rate / radius,
        "outward_force": v["load_mass"] * speed**2 * radius,
        "energy": total * speed**2 / 2.0,
        "turned_angle": math.degrees(speed * v["time"] / 2.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Slewing inertia of a crane and force at the jib head",
        version="1.0.0",
        summary="Moment of inertia of all slewing parts of a crane about its axis, the torque to start and stop it, the same mass at the jib head, and the side force there.",
        keywords=(
            "crane slewing moment of inertia",
            "slewing torque acceleration crane",
            "reduced mass at jib head",
            "tangential force jib head",
            "起重机 回转 转动惯量",
            "塔吊 回转启动 回转力矩",
            "臂端 切向力 等效质量",
        ),
        inputs=(
            Param(
                "parts",
                "Slewing parts: jib, counter jib, ballast, winches, turntable.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    positive("mass", "Mass.", "t", "m_i"),
                    Param(
                        "place", "Its center from the slewing axis. The sign does not matter.", unit="m", symbol="r_i"
                    ),
                    Param(
                        "length",
                        "Its length along the radius, 0 for a short part.",
                        unit="m",
                        symbol="l_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            optional_zero("load_mass", "Mass of load and hook block.", "t", "m_Q", "no load"),
            positive("radius", "Radius of the load and of the jib head.", "m", "R"),
            positive("slewing_speed", "Slewing speed in turns per minute.", "rpm", "n"),
            positive("time", "Time to reach this speed or to stop.", "s", "t_a"),
            optional_zero(
                "resistance", "Torque of friction, wind or slope against the motion.", "kN*m", "M_r", "left out"
            ),
        ),
        outputs=(
            Output("parts_inertia", "Moment of inertia of the parts.", "t*m**2", "J_0"),
            Output("load_inertia", "Moment of inertia of the load.", "t*m**2", "J_Q"),
            Output("total_inertia", "Both together.", "t*m**2", "J"),
            Output("reduced_mass", "Mass at the jib head that acts like all parts.", "t", "m_r"),
            Output("angular_acceleration", "Angular acceleration.", "rad/s**2", "ε"),
            Output("drive_torque", "Torque to start.", "kN*m", "M_1"),
            Output("stop_torque", "Torque of the brake to stop. Negative: friction alone stops faster.", "kN*m", "M_2"),
            Output("load_force", "Side force of the load at the jib head.", "kN", "F_Q"),
            Output("head_force", "Side force at the jib head that acts like all masses.", "kN", "F_t"),
            Output("outward_force", "Outward force of the load at full speed.", "kN", "F_c"),
            Output("energy", "Energy of the turning masses.", "kJ", "E"),
            Output("turned_angle", "Angle turned while starting or stopping.", "deg", "φ"),
        ),
        formulas=(
            "J_0 = Σ m_i·(r_i² + l_i²/12), J_Q = m_Q·R², J = J_0 + J_Q, m_r = J_0/R²",
            "ω = 2·π·n, ε = ω/t_a",
            "M_1 = J·ε + M_r, M_2 = J·ε − M_r",
            "F_Q = m_Q·ε·R, F_t = J·ε/R, F_c = m_Q·ω²·R",
            "E = J·ω²/2, φ = ω·t_a/2",
        ),
        assumptions=(
            "The speed grows and falls evenly. Each part is short or a slender bar along the radius.",
            "The load moves with the jib head.",
        ),
        limitations=(
            "A load on a rope swings and pulls up to twice this side force if the start is sudden.",
            "The torque is at the slewing ring. Divide by the gear ratio and the efficiency for the motor, and add its own inertia.",
        ),
        sources=(DYNAMICS,),
        related=("mechanical/K-1205", "mechanical/K-1204", "mechanical/K-7107", "mechanical/K-8001"),
        formula=_formula,
    )
)
