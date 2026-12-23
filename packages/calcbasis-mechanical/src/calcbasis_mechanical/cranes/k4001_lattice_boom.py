"""mechanical/K-4001 — forces in a boom that hangs on luffing ropes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4001"


def _formula(v, ctx):
    length, turn = v["boom_length"], math.radians(v["boom_angle"])
    rope = math.radians(v["rope_angle"])
    load = v["load_mass"] * GRAVITY * v["dynamic_factor"]
    boom = v["boom_mass"] * GRAVITY
    centre = v["boom_centre"] if v["boom_centre"] is not None else length / 2.0
    if centre > length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the centre of the boom lies beyond its head.",
            hint="Enter the distance from the foot pin.",
        )
    hoist = load / (v["rope_parts"] * v["reeving_efficiency"])
    pull = (load * length + boom * centre) * math.cos(turn) / (length * math.sin(rope))
    head = load * math.sin(turn) + hoist + pull * math.cos(rope)
    foot = head + boom * math.sin(turn)
    across = (load + boom) * math.cos(turn) - pull * math.sin(rope)
    side, wind = v["side_force"], v["side_wind"]
    sideways = side * length + wind * length**2 / 2.0
    weight = boom / length
    return {
        "luffing_pull": pull,
        "axial_head": head,
        "axial_foot": foot,
        "weight_moment": weight * length**2 * math.cos(turn) / 8.0,
        "side_moment": sideways,
        "side_shear": side + wind * length,
        "hoist_rope_pull": hoist,
        "foot_force": math.hypot(foot, across),
        "foot_across": across,
        "radius": length * math.cos(turn),
        "load_force": load,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Lattice boom on luffing ropes: axial force and moments",
        version="1.0.0",
        summary="Pull of the luffing ropes, axial force at the head and the foot, moment from the own weight and side moment of a crane boom that is held by ropes at its head.",
        keywords=(
            "lattice boom axial force",
            "crawler crane boom compression",
            "boom suspension rope force",
            "luffing rope pull boom",
            "side load on boom moment",
            "桁架臂 轴力",
            "变幅绳 拉力",
            "履带吊 臂架 受力",
        ),
        inputs=(
            positive("boom_length", "From the foot pin to the head.", "m", "L"),
            Param("boom_angle", "Boom above the horizontal.", unit="deg", symbol="θ", hard_min=0.0, hard_max=88.0),
            Param(
                "rope_angle",
                "Angle between the boom and the luffing ropes at the head.",
                unit="deg",
                symbol="β",
                hard_min=2.0,
                hard_max=120.0,
            ),
            positive("load_mass", "Load with hook block and lifting gear.", "t", "m_Q"),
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
                "Centre of the boom mass from the foot pin.",
                "m",
                "r_b",
                required=False,
                default_reason="half of the length",
            ),
            Param(
                "rope_parts",
                "Parts of the hoist rope that carry the load. One rope runs from the head along the boom to the winch.",
                unit="1",
                symbol="n",
                default=1,
                default_reason="one part, the largest rope pull",
                hard_min=1,
                hard_max=40,
                whole=True,
            ),
            Param(
                "reeving_efficiency",
                "Efficiency of the hook block and the head sheaves.",
                unit="1",
                symbol="η",
                default=1.0,
                default_reason="no friction",
                hard_min=0.3,
                hard_max=1.0,
            ),
            optional_zero(
                "side_force",
                "Side force at the head, from slewing, wind on the load or side pull.",
                "kN",
                "F_s",
                "none",
            ),
            optional_zero("side_wind", "Side wind and inertia for each metre of boom.", "kN/m", "w", "none"),
        ),
        outputs=(
            Output("luffing_pull", "Pull of all luffing ropes together.", "kN", "T"),
            Output("axial_head", "Compression in the boom below the head.", "kN", "N_h"),
            Output("axial_foot", "Compression at the foot.", "kN", "N_f"),
            Output("weight_moment", "Moment in the middle of the boom from its weight, spread evenly.", "kN*m", "M_g"),
            Output("side_moment", "Side moment at the foot.", "kN*m", "M_s"),
            Output("side_shear", "Side force at the foot.", "kN", "V_s"),
            Output("hoist_rope_pull", "Pull of the hoist rope along the boom.", "kN", "S"),
            Output("foot_force", "Force on the foot pins in the plane of the boom.", "kN", "R_f"),
            Output("foot_across", "Part of it across the boom.", "kN", "Q_f"),
            Output("radius", "Radius of the head from the foot pin.", "m", "r"),
            Output("load_force", "Force of the load with its factor.", "kN", "F_Q"),
        ),
        formulas=(
            "F_Q = φ·m_Q·g, G = m_b·g, S = F_Q/(n·η), r = L·cos θ",
            "T = (F_Q·L + G·r_b)·cos θ/(L·sin β)",
            "N_h = F_Q·sin θ + S + T·cos β, N_f = N_h + G·sin θ",
            "M_g = G·L·cos θ/8",
            "M_s = F_s·L + w·L²/2, V_s = F_s + w·L",
            "Q_f = (F_Q + G)·cos θ − T·sin β, R_f = √(N_f² + Q_f²)",
        ),
        assumptions=(
            "The ropes and the load act on the axis of the boom at its head. The hoist rope runs along the axis.",
            "The foot is a hinge in the plane of the boom and stiff to the side.",
        ),
        limitations=(
            "First-order forces. A long boom bends under its axial force and the moments grow. Add this in the stability check.",
            "Offsets of the head sheaves and of the ropes give an extra moment at the head. It is left out.",
            "Jibs, mid-point ropes and booms on cylinders are separate.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4202", "mechanical/K-2407", "mechanical/K-2406", "mechanical/K-1205"),
        formula=_formula,
    )
)
