"""mechanical/K-8107 — container spreader with twistlocks."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-8107"


def _formula(v, ctx):
    force = v["load_factor"] * v["container_mass"] * GRAVITY
    along, across = v["offset_along"] / v["lock_length"], v["offset_across"] / v["lock_width"]
    if 2.0 * (along + across) >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with this center of mass one twistlock carries nothing.",
            hint="The four locks only share the load like this for a smaller offset.",
        )
    most = v["uneven_factor"] * force / 4.0 * (1.0 + 2.0 * along + 2.0 * across)
    end = force / 2.0 * (1.0 + 2.0 * along)
    if v["hanger_distance"] >= v["lock_length"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ropes hold the spreader beyond its twistlocks.",
            hint="The distance between the hangers must be smaller than the length between the locks.",
        )
    lever = (v["lock_length"] - v["hanger_distance"]) / 2.0
    moment = end * lever + v["arm_mass"] * GRAVITY * lever / 2.0
    result = {
        "load_force": force,
        "largest_lock": most,
        "least_lock": force / 4.0 * (1.0 - 2.0 * along - 2.0 * across),
        "end_force": end,
        "arm_moment": moment,
        "lock_stress": 4.0 * most * 1000.0 / (math.pi * v["shank_diameter"] ** 2),
        "diagonal_lock": force / 2.0,
    }
    if v["head_area"] is not None:
        result["head_pressure"] = most * 10.0 / v["head_area"]
    if v["arm_modulus"] is not None:
        result["arm_stress"] = moment * 1000.0 / v["arm_modulus"]
    if v["lock_limit"] is not None:
        result["lock_utilization"] = most / v["lock_limit"] * 100.0
        if most > v["lock_limit"]:
            ctx.warn("lock_overloaded", "A twistlock carries more than you allow.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Container spreader: twistlock forces and end beams",
        version="1.0.0",
        summary="Force and stress in the twistlocks of a container spreader when the cargo is off center, and the moment and stress in the arms that reach out to the locks.",
        keywords=(
            "container spreader twistlock force",
            "off center container load twistlock",
            "telescopic spreader beam bending",
            "集装箱吊具 旋锁 受力",
            "吊具 旋锁 偏载",
            "伸缩吊具 主梁 弯矩",
        ),
        inputs=(
            positive("container_mass", "Mass of the loaded container.", "t", "m_C"),
            positive(
                "load_factor", "Dynamic factor on the load.", None, "φ", default=1.0, default_reason="load at rest"
            ),
            positive("lock_length", "Distance between the locks along the container.", "m", "L"),
            positive("lock_width", "Distance between the locks across the container.", "m", "B"),
            optional_zero(
                "offset_along", "Center of mass from the middle, along the container.", "m", "e_x", "in the middle"
            ),
            optional_zero(
                "offset_across", "Center of mass from the middle, across the container.", "m", "e_y", "in the middle"
            ),
            positive(
                "uneven_factor",
                "Factor for uneven corners of a stiff container and spreader.",
                None,
                "k",
                default=1.0,
                default_reason="even contact",
            ),
            positive(
                "hanger_distance",
                "Distance between the points where ropes or head block hold the spreader, along it.",
                "m",
                "c",
            ),
            optional_zero("arm_mass", "Mass of the arms and end beam on one side.", "t", "m_a", "left out"),
            positive("shank_diameter", "Least diameter of the twistlock shank.", "mm", "d"),
            positive("head_area", "Area of the twistlock head on the corner casting.", "cm**2", "A_k", required=False),
            positive("arm_modulus", "Section modulus of all arms of one side.", "cm**3", "W", required=False),
            positive("lock_limit", "Largest force that you allow in a lock.", "kN", "P_a", required=False),
        ),
        outputs=(
            Output("load_force", "Weight of the container with the dynamic factor.", "kN", "F"),
            Output("largest_lock", "Force in the most loaded lock.", "kN", "P_1"),
            Output("least_lock", "Force in the least loaded lock.", "kN", "P_4"),
            Output(
                "diagonal_lock",
                "Force in each lock if only two locks on a diagonal carry a centered load.",
                "kN",
                "P_2",
            ),
            Output("lock_stress", "Tension in the shank of the most loaded lock.", "MPa", "σ_1"),
            Output("lock_utilization", "Lock force over the allowed force.", "percent", "η"),
            Output("head_pressure", "Pressure below the lock head.", "MPa", "p"),
            Output("end_force", "Force of both locks at the heavier end.", "kN", "R"),
            Output("arm_moment", "Moment of the arms at the hanger.", "kN*m", "M"),
            Output("arm_stress", "Bending stress in the arms.", "MPa", "σ_2"),
        ),
        formulas=(
            "F = φ·m_C·g",
            "P_1 = k·F/4·(1 + 2·e_x/L + 2·e_y/B), P_4 = F/4·(1 − 2·e_x/L − 2·e_y/B), P_2 = F/2",
            "R = F/2·(1 + 2·e_x/L), j = (L − c)/2, M = R·j + m_a·g·j/2",
            "σ_1 = 4·P_1/(π·d²), p = P_1/A_k, σ_2 = M/W, η = P_1/P_a",
        ),
        assumptions=(
            "Four equally stiff locks share the load like a stiff plate on four springs.",
            "The arms stick out from the hanger points like cantilevers.",
        ),
        limitations=(
            "Stiff containers can hang on two or three locks. Compare with the force on one diagonal.",
            "Head, shank fillet and nut of a twistlock need a fatigue check and regular crack tests.",
            "The lever of the lock and the box of the end beam add bending that is not covered here.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-9301", "mechanical/K-6109", "mechanical/K-6106", "mechanical/G-9307"),
        formula=_formula,
    )
)
