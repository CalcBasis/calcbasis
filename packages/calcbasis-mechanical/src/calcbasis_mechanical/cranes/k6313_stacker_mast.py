"""mechanical/K-6313 — mast of a stacker crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6313"


def _formula(v, ctx):
    height, place = v["mast_height"], v["carriage_height"]
    if place > height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the carriage is above the top of the mast.",
            hint="Measure both heights from the bottom beam.",
        )
    stiff = v["elastic_modulus"] * v["mast_inertia"] * 0.01  # kN·m²
    push = v["dynamic_factor"] * v["acceleration"]
    top, line = v["top_mass"] * push, v["mast_mass"] / height * push
    middle = v["carriage_mass"] * push
    lean = v["carriage_mass"] * GRAVITY * v["carriage_offset"]
    foot = top * height + line * height**2 / 2.0 + middle * place + lean
    drop = top * height**3 / 3.0 + line * height**4 / 8.0
    drop += middle * place**2 * (3.0 * height - place) / 6.0 + lean * place * (2.0 * height - place) / 2.0
    bend = drop / stiff
    weight = (v["top_mass"] + v["mast_mass"] + v["carriage_mass"]) * GRAVITY
    if v["base_stiffness"] is None:
        root, turn = math.pi / 2.0, 0.0
    else:
        ratio = v["base_stiffness"] * height / stiff
        low, high = 0.0, math.pi / 2.0
        for _ in range(80):
            root = 0.5 * (low + high)
            low, high = (root, high) if root * math.tan(root) < ratio else (low, root)
        turn = foot / v["base_stiffness"]
    critical = root**2 * stiff / height**2
    if weight >= critical:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the mast buckles under its own load.",
            hint="Take a stiffer mast or a stiffer joint at the bottom beam.",
        )
    grow = 1.0 / (1.0 - weight / critical)
    first = bend + turn * height
    result = {
        "foot_moment": foot,
        "mast_bending": bend * 1000.0,
        "base_part": turn * height * 1000.0,
        "top_movement": first * 1000.0,
        "critical_load": critical,
        "growth_factor": grow,
        "total_movement": first * grow * 1000.0,
        "total_moment": foot * grow,
    }
    if v["mast_modulus"] is not None and v["mast_area"] is not None:
        result["mast_stress"] = foot * grow * 1000.0 / v["mast_modulus"] + weight * 10.0 / v["mast_area"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stacker crane mast: movement of the top and stress",
        version="1.0.0",
        summary="Movement of the mast top of a stacker crane during starting or braking, the moment at its foot, the buckling load, and the growth of both from the weight on the mast.",
        keywords=(
            "stacker crane mast deflection",
            "storage retrieval machine mast sway",
            "AS/RS crane mast bending acceleration",
            "堆垛机 立柱 挠度",
            "堆垛起重机 立柱 稳定",
            "巷道堆垛机 加速 立柱 摆动",
        ),
        inputs=(
            positive("mast_height", "Height of the mast above the bottom beam.", "m", "h"),
            positive("mast_mass", "Mass of the mast, spread evenly.", "t", "m_m"),
            optional_zero("top_mass", "Mass at the top: head, sheaves, guide rollers.", "t", "m_t", "left out"),
            positive("carriage_mass", "Mass of lifting carriage, forks and load.", "t", "m_Q"),
            positive("carriage_height", "Height of the carriage above the bottom beam.", "m", "z"),
            optional_zero(
                "carriage_offset", "Its center from the mast axis, along the aisle.", "m", "e", "on the axis"
            ),
            positive("acceleration", "Acceleration or braking along the aisle.", "m/s**2", "a"),
            Param(
                "dynamic_factor",
                "Factor for the sudden start of this force.",
                symbol="φ",
                default=1.0,
                default_reason="slow start",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("mast_inertia", "Second moment of area of the mast for bending along the aisle.", "cm**4", "I"),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E"),
            positive(
                "base_stiffness",
                "Moment per radian of the bottom beam at the mast foot. Empty: rigid.",
                "kN*m/rad",
                "k_θ",
                required=False,
            ),
            positive("mast_modulus", "Section modulus of the mast.", "cm**3", "W", required=False),
            positive("mast_area", "Area of the mast.", "cm**2", "A", required=False),
        ),
        outputs=(
            Output("foot_moment", "Moment at the mast foot.", "kN*m", "M"),
            Output("mast_bending", "Movement of the top from bending of the mast.", "mm", "u_m"),
            Output("base_part", "Movement of the top from the bottom beam.", "mm", "u_b"),
            Output("top_movement", "Both together.", "mm", "u"),
            Output("critical_load", "Buckling load of the mast with its bottom joint.", "kN", "N_cr"),
            Output("growth_factor", "Growth from the weight on the bent mast.", "1", "k"),
            Output("total_movement", "Movement of the top with this growth.", "mm", "u_2"),
            Output("total_moment", "Moment at the foot with this growth.", "kN*m", "M_2"),
            Output("mast_stress", "Largest stress at the foot.", "MPa", "σ"),
        ),
        formulas=(
            "F_t = m_t·φ·a, q = m_m·φ·a/h, F_Q = m_Q·φ·a, M_e = m_Q·g·e",
            "M = F_t·h + q·h²/2 + F_Q·z + M_e",
            "u_m = [F_t·h³/3 + q·h⁴/8 + F_Q·z²·(3·h − z)/6 + M_e·z·(2·h − z)/2]/(E·I)",
            "u_b = M·h/k_θ, u = u_m + u_b",
            "x·tan x = k_θ·h/(E·I), rigid foot: x = π/2, N_cr = x²·E·I/h²",
            "k = 1/(1 − N/N_cr), N = (m_t + m_m + m_Q)·g, u_2 = k·u, M_2 = k·M",
            "σ = M_2/W + N/A",
        ),
        assumptions=(
            "The top is free along the aisle, since its guide rollers only hold it sideways.",
            "The whole weight is taken at the top for buckling, on the safe side.",
        ),
        limitations=(
            "The mast swings on after the drive stops. Waiting for it to calm down often sets the cycle time.",
            "Masts with two columns act as a frame and move much less.",
            "Fork loads across the aisle bend the mast the other way and need their own check.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-1201", "mechanical/K-5009", "mechanical/K-2505", "mechanical/K-1204"),
        formula=_formula,
    )
)
