"""mechanical/K-4109 — luffing cylinder force and boom pivot force."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4109"


def _formula(v, ctx):
    length, along, below = v["boom_length"], v["pin_distance"], v["pin_offset"]
    turn = math.radians(v["boom_angle"])
    cos, sin = math.cos(turn), math.sin(turn)
    load = v["load_mass"] * GRAVITY * v["dynamic_factor"]
    boom = v["boom_mass"] * GRAVITY
    centre = v["boom_centre"] if v["boom_centre"] is not None else length / 2.0
    # Boom pivot in the origin, x forward, y up.
    pin = (along * cos + below * sin, along * sin - below * cos)
    foot = (v["base_forward"], -v["base_below"])
    line = (pin[0] - foot[0], pin[1] - foot[1])
    stroke = math.hypot(*line)
    if stroke < 1e-6:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: both cylinder pins are at one place.", hint="Check the pin positions."
        )
    unit = (line[0] / stroke, line[1] / stroke)
    lever = foot[0] * unit[1] - foot[1] * unit[0]
    if lever < 0.01 * stroke:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cylinder points at the boom pivot and cannot lift the boom.",
            hint="Move the lower pin forward or down, or change the boom angle.",
        )
    moment = (load * length + boom * centre) * cos
    force = moment / lever
    hoist = load / v["rope_parts"]
    pivot = (hoist * cos - force * unit[0], load + boom + hoist * sin - force * unit[1])
    return {
        "cylinder_force": force,
        "each_cylinder": force / v["cylinders"],
        "cylinder_length": stroke,
        "lever_arm": lever,
        "pivot_force": math.hypot(*pivot),
        "pivot_horizontal": pivot[0],
        "pivot_vertical": pivot[1],
        "load_moment": moment,
        "pin_moment": load * (length - along) * cos,
        "boom_compression": load * sin + hoist,
        "radius": length * cos - v["pivot_behind"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Boom luffing cylinder and pivot force",
        version="1.0.0",
        summary="Force and length of the hydraulic cylinder that holds a crane boom, its lever arm, the force on the boom pivot and the boom moment at the cylinder pin for one boom angle.",
        keywords=(
            "boom cylinder force",
            "luffing cylinder crane",
            "derricking cylinder load",
            "boom pivot pin force",
            "truck crane lift cylinder",
            "变幅油缸 受力",
            "臂根铰点 反力",
            "随车吊 油缸 推力",
        ),
        inputs=(
            positive("boom_length", "From the pivot to the boom head.", "m", "L"),
            Param("boom_angle", "Boom above the horizontal.", unit="deg", symbol="θ", hard_min=-30.0, hard_max=88.0),
            positive("load_mass", "Load with hook block.", "t", "m_Q"),
            Param(
                "dynamic_factor",
                "Factor for hoisting on the load.",
                unit="1",
                symbol="φ",
                default=1.0,
                default_reason="static load",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("boom_mass", "Mass of the boom.", "t", "m_b"),
            positive(
                "boom_centre",
                "Centre of the boom mass from the pivot.",
                "m",
                "r_b",
                required=False,
                default_reason="half of the length",
            ),
            positive("pin_distance", "Upper cylinder pin, from the pivot along the boom.", "m", "d"),
            optional_zero(
                "pin_offset", "Upper cylinder pin below the line from pivot to head.", "m", "f", "on the line"
            ),
            positive("base_forward", "Lower cylinder pin in front of the pivot.", "m", "a"),
            positive("base_below", "Lower cylinder pin below the pivot.", "m", "c"),
            Param(
                "cylinders",
                "Cylinders side by side.",
                unit="1",
                symbol="z",
                default=1,
                default_reason="one cylinder",
                hard_min=1,
                hard_max=4,
                whole=True,
            ),
            Param(
                "rope_parts",
                "Parts of the hoist rope that carry the load, for the rope pull along the boom.",
                unit="1",
                symbol="n",
                default=1,
                default_reason="one part, the largest rope pull",
                hard_min=1,
                hard_max=40,
                whole=True,
            ),
            optional_zero("pivot_behind", "Pivot behind the slew axis, for the radius.", "m", "u", "pivot on the axis"),
        ),
        outputs=(
            Output("cylinder_force", "Push of all cylinders together.", "kN", "F"),
            Output("each_cylinder", "Push of one cylinder.", "kN", "F_1"),
            Output("cylinder_length", "Distance between the cylinder pins.", "m", "l_c"),
            Output("lever_arm", "Lever arm of the cylinder about the pivot.", "m", "p"),
            Output("pivot_force", "Force on the boom pivot.", "kN", "R"),
            Output("pivot_horizontal", "Horizontal part on the boom, positive to the front.", "kN", "R_x"),
            Output("pivot_vertical", "Vertical part on the boom, positive up.", "kN", "R_y"),
            Output("load_moment", "Moment of load and boom about the pivot.", "kN*m", "M"),
            Output("pin_moment", "Boom moment at the cylinder pin from the load alone.", "kN*m", "M_d"),
            Output("boom_compression", "Compression in the boom beyond the pin from load and hoist rope.", "kN", "N"),
            Output("radius", "Radius of the load from the slew axis.", "m", "r"),
        ),
        formulas=(
            "x_2 = d·cos θ + f·sin θ, y_2 = d·sin θ − f·cos θ, x_1 = a, y_1 = −c",
            "l_c = √((x_2 − x_1)² + (y_2 − y_1)²), p = (a·(y_2 − y_1) + c·(x_2 − x_1))/l_c",
            "M = (φ·m_Q·L + m_b·r_b)·g·cos θ, F = M/p, F_1 = F/z",
            "S = φ·m_Q·g/n, R_x = S·cos θ − F·(x_2 − x_1)/l_c, R_y = (φ·m_Q + m_b)·g + S·sin θ − F·(y_2 − y_1)/l_c, R = √(R_x² + R_y²)",
            "M_d = φ·m_Q·g·(L − d)·cos θ, N = φ·m_Q·g·sin θ + S",
            "r = L·cos θ − u",
        ),
        assumptions=(
            "The hoist rope runs from the head to a winch on the turntable, close to the boom axis, so its pull has no lever arm about the pivot.",
            "The weight of the cylinder is left out.",
        ),
        limitations=(
            "One boom angle at a time. Run the page for the lowest and the highest angle and for some in between.",
            "Buckling of the cylinder and its pressure are separate. Wind and slewing are not included.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4102", "mechanical/F-3208", "mechanical/K-7003"),
        formula=_formula,
    )
)
