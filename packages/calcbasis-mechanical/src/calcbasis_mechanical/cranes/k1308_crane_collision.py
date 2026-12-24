"""mechanical/K-1308 — collision of two cranes on one track."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-1308"


def _formula(v, ctx):
    one, two = v["first_mass"], v["second_mass"]
    speed = v["first_speed"] + v["second_speed"]
    if speed <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the cranes do not run into each other.",
            hint="Enter speeds toward each other as positive. Their sum must be above zero.",
        )
    pairs = v["buffer_pairs"]
    soft = 1.0 / v["first_stiffness"]
    if v["second_stiffness"] is not None:
        soft += 1.0 / v["second_stiffness"]
    stiff = pairs / soft  # kN/m
    joint = one * two / (one + two)  # t
    energy = 0.5 * joint * speed**2  # kJ
    force = speed * math.sqrt(stiff * joint)  # kN
    each = force / pairs
    result = {
        "joint_mass": joint,
        "closing_speed": speed,
        "energy": energy,
        "total_force": force,
        "buffer_force": each,
        "first_stroke": each / v["first_stiffness"] * 1000.0,
        "first_deceleration": force / one,
        "second_deceleration": force / two,
        "contact_time": math.pi * math.sqrt(joint / stiff),
        "wall_force": v["first_speed"] * math.sqrt(pairs * v["first_stiffness"] * one),
    }
    if v["second_stiffness"] is not None:
        result["second_stroke"] = each / v["second_stiffness"] * 1000.0
    if v["buffer_stroke"] is not None:
        far = max(result["first_stroke"], result.get("second_stroke", 0.0))
        if far > v["buffer_stroke"] * (1.0 + 1e-9):
            ctx.warn("buffer_solid", "A buffer needs more stroke than it has. The true force is much larger.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Collision of two cranes on one track",
        version="1.0.0",
        summary="Energy, buffer force, strokes and decelerations when two cranes or two trolleys on the same rails run into each other with spring or elastomer buffers.",
        keywords=(
            "two cranes collision buffer force",
            "crane to crane impact",
            "equivalent mass collision",
            "buffers in series crane",
            "两台起重机 相撞 缓冲力",
            "起重机 碰撞 等效质量",
            "同轨 起重机 缓冲器 行程",
        ),
        inputs=(
            positive("first_mass", "Mass of the first crane, without a load that can swing.", "t", "m_1"),
            positive("second_mass", "Mass of the second crane.", "t", "m_2"),
            positive("first_speed", "Speed of the first crane toward the second one.", "m/s", "v_1"),
            Param(
                "second_speed",
                "Speed of the second crane toward the first one. Negative: it runs away.",
                unit="m/s",
                symbol="v_2",
                default=0.0,
                default_reason="it stands still",
            ),
            positive("first_stiffness", "Stiffness of one buffer of the first crane.", "kN/m", "c_1"),
            positive(
                "second_stiffness",
                "Stiffness of one buffer of the second crane. Empty: it has a bare stop.",
                "kN/m",
                "c_2",
                required=False,
            ),
            Param(
                "buffer_pairs",
                "Places where the cranes touch, usually one on each rail.",
                symbol="n",
                default=2.0,
                default_reason="one on each rail",
                hard_min=1.0,
                hard_max=8.0,
            ),
            positive("buffer_stroke", "Largest stroke of a buffer.", "mm", "u_a", required=False),
        ),
        outputs=(
            Output("joint_mass", "Mass that counts for the collision.", "t", "m_e"),
            Output("closing_speed", "Closing speed.", "m/s", "v"),
            Output("energy", "Energy that all buffers take.", "kJ", "E"),
            Output("total_force", "Largest force between the cranes.", "kN", "F"),
            Output("buffer_force", "Largest force of one buffer.", "kN", "F_1"),
            Output("first_stroke", "Stroke of a buffer of the first crane.", "mm", "u_1"),
            Output("second_stroke", "Stroke of a buffer of the second crane.", "mm", "u_2"),
            Output("first_deceleration", "Largest deceleration of the first crane.", "m/s**2", "a_1"),
            Output("second_deceleration", "Largest acceleration of the second crane.", "m/s**2", "a_2"),
            Output("contact_time", "Time of contact.", "s", "t_c"),
            Output("wall_force", "Force if the first crane ran against a fixed stop instead.", "kN", "F_w"),
        ),
        formulas=(
            "m_e = m_1·m_2/(m_1 + m_2), v = v_1 + v_2, E = m_e·v²/2",
            "c = n/(1/c_1 + 1/c_2)",
            "F = v·√(c·m_e), F_1 = F/n",
            "u_1 = F_1/c_1, u_2 = F_1/c_2",
            "a_1 = F/m_1, a_2 = F/m_2, t_c = π·√(m_e/c)",
            "F_w = v_1·√(n·c_1·m_1)",
        ),
        assumptions=(
            "The buffers act like springs, the cranes are stiff, and both sides touch at the same time.",
            "Drives and brakes are off during the short contact.",
        ),
        limitations=(
            "Hydraulic buffers have another force curve. Their force is about the energy over the stroke.",
            "A load on guided masts moves with the crane. Add its mass then.",
            "A skewed crane hits with one side first, which gives a larger force there.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-1306", "mechanical/K-1201", "mechanical/K-1204", "mechanical/K-3305"),
        formula=_formula,
    )
)
