"""mechanical/K-4309 — jib crane with two arms."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4309"


def _formula(v, ctx):
    inner, outer = v["inner_length"], v["outer_length"]
    bend = math.radians(v["fold_angle"])
    cos, sin = math.cos(bend), math.sin(bend)
    load = v["load_factor"] * v["load_mass"] * GRAVITY
    first, second = v["inner_mass"] * GRAVITY, v["outer_mass"] * GRAVITY
    joint = load * outer + second * outer / 2.0
    root = (load + second) * inner + first * inner / 2.0 + joint * cos
    twist = joint * sin
    whole = math.hypot(root, twist)
    result = {
        "reach": math.sqrt(inner**2 + outer**2 + 2.0 * inner * outer * cos),
        "joint_moment": joint,
        "joint_force": joint / v["joint_distance"],
        "inner_moment": root,
        "inner_torque": twist,
        "column_moment": whole,
        "column_force": whole / v["column_distance"],
        "vertical_force": load + first + second,
    }
    if v["elastic_modulus"] is not None and None not in (v["inner_inertia"], v["outer_inertia"], v["inner_torsion"]):
        one = v["elastic_modulus"] * v["inner_inertia"] * 0.01
        two = v["elastic_modulus"] * v["outer_inertia"] * 0.01
        turn = v["elastic_modulus"] / 2.6 * v["inner_torsion"] * 0.01
        ahead = outer * cos
        drop = load * (inner**3 / 3.0 + inner**2 * ahead + inner * ahead**2) / one
        drop += load * inner * (outer * sin) ** 2 / turn + load * outer**3 / (3.0 * two)
        result["hook_drop"] = drop * 1000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Articulated jib crane with two arms",
        version="1.0.0",
        summary="Moments in both arms of an articulated jib crane at any fold angle, the torque in the inner arm, the side forces in the joint and at the column, and how far the hook sinks.",
        keywords=(
            "articulated jib crane forces",
            "two arm jib crane torsion inner arm",
            "folding arm jib joint bearing",
            "铰接悬臂吊 折臂",
            "双臂悬臂起重机 内臂 扭矩",
            "关节式 悬臂吊 受力",
        ),
        inputs=(
            positive("load_mass", "Mass of load and hoist.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("inner_length", "Length of the inner arm, column axis to joint.", "m", "l_1"),
            positive("outer_length", "Length of the outer arm, joint to hook.", "m", "l_2"),
            Param(
                "fold_angle",
                "Angle between both arms, 0 for a straight jib.",
                unit="deg",
                symbol="φ_k",
                hard_min=0.0,
                hard_max=180.0,
            ),
            optional_zero("inner_mass", "Mass of the inner arm.", "t", "m_1", "left out"),
            optional_zero("outer_mass", "Mass of the outer arm.", "t", "m_2", "left out"),
            positive("joint_distance", "Height between the two bearings of the joint.", "m", "h_2"),
            positive("column_distance", "Height between the two bearings at the column.", "m", "h_1"),
            positive("inner_inertia", "Second moment of area of the inner arm.", "cm**4", "I_1", required=False),
            positive("inner_torsion", "Torsion constant of the inner arm.", "cm**4", "I_t", required=False),
            positive("outer_inertia", "Second moment of area of the outer arm.", "cm**4", "I_2", required=False),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E", required=False),
        ),
        outputs=(
            Output("reach", "Radius of the hook.", "m", "R"),
            Output("joint_moment", "Moment in the outer arm at the joint.", "kN*m", "M_2"),
            Output("joint_force", "Side force at each bearing of the joint.", "kN", "H_2"),
            Output("inner_moment", "Bending moment of the inner arm at the column.", "kN*m", "M_1"),
            Output("inner_torque", "Torque in the inner arm.", "kN*m", "T_1"),
            Output("column_moment", "Moment on the column.", "kN*m", "M_c"),
            Output("column_force", "Side force at each bearing of the column.", "kN", "H_1"),
            Output("vertical_force", "Weight on the column.", "kN", "V"),
            Output("hook_drop", "How far the hook sinks from the load.", "mm", "f"),
        ),
        formulas=(
            "F = φ·m_Q·g, R = √(l_1² + l_2² + 2·l_1·l_2·cos φ_k), V = F + (m_1 + m_2)·g",
            "M_2 = F·l_2 + m_2·g·l_2/2, H_2 = M_2/h_2",
            "M_1 = (F + m_2·g)·l_1 + m_1·g·l_1/2 + M_2·cos φ_k, T_1 = M_2·sin φ_k",
            "M_c = √(M_1² + T_1²), H_1 = M_c/h_1",
            "f = F·[(l_1³/3 + l_1²·c + l_1·c²)/(E·I_1) + l_1·s²/(G·I_t) + l_2³/(3·E·I_2)]",
            "c = l_2·cos φ_k, s = l_2·sin φ_k, G = E/2.6",
        ),
        assumptions=(
            "Both arms are level bars with even weight, and the load hangs at the end of the outer arm.",
            "G = E/2.6 holds for steel and aluminium with a Poisson ratio of 0.3.",
        ),
        limitations=(
            "Bending of the column and play in the bearings let the hook sink further.",
            "A sloping arm drifts by itself. See the page for the push force of a jib crane.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4308", "mechanical/K-4301", "mechanical/K-4305", "mechanical/K-4302"),
        formula=_formula,
    )
)
