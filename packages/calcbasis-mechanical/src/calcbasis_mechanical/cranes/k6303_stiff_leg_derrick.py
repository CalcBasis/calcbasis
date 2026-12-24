"""mechanical/K-6303 — forces of a stiff-leg derrick."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6303"


def _formula(v, ctx):
    height, base = v["mast_height"], v["leg_base"]
    spread = math.radians(v["leg_spread"])
    turn = math.radians(v["slew_angle"])
    load = v["load_mass"] * v["load_factor"]
    moment = GRAVITY * (load * v["radius"] + v["boom_mass"] * v["boom_center"])
    pull = moment / height
    weight = GRAVITY * (load + v["boom_mass"] + v["mast_mass"])
    long = math.hypot(height, base) / base
    flat = [pull * math.sin(spread / 2.0 - s * turn) / math.sin(spread) for s in (1.0, -1.0)]
    top = pull / math.sin(spread)
    result = {
        "moment": moment,
        "head_pull": pull,
        "first_leg": flat[0] * long,
        "second_leg": flat[1] * long,
        "first_uplift": flat[0] * height / base,
        "second_uplift": flat[1] * height / base,
        "mast_foot": weight + (flat[0] + flat[1]) * height / base,
        "largest_leg": top * long,
        "largest_uplift": top * height / base,
        "largest_mast": weight + pull / math.cos(spread / 2.0) * height / base,
        "sill_force": max(abs(flat[0]), abs(flat[1])),
    }
    if v["leg_weight"] is not None:
        need = result["largest_uplift"] * v["uplift_safety"] / GRAVITY - v["leg_weight"]
        result["ballast"] = max(need, 0.0)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stiff-leg derrick: leg, mast and anchor forces",
        version="1.0.0",
        summary="Forces in the two stiff legs, the mast and the anchors of a stiff-leg derrick at one slewing angle and the largest values over all angles, with the ballast on the leg feet.",
        keywords=(
            "stiff leg derrick forces",
            "derrick crane leg uplift",
            "derrick mast compression",
            "derrick ballast anchor",
            "斜撑式 桅杆起重机 内力",
            "刚性腿 桅杆吊 压重",
            "桅杆起重机 斜撑 上拔力",
        ),
        inputs=(
            positive("load_mass", "Mass of load and hook block.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("radius", "Radius of the load from the mast.", "m", "R"),
            optional_zero("boom_mass", "Mass of the boom.", "t", "m_b", "left out"),
            optional_zero("boom_center", "Its center from the mast.", "m", "x_b", "at the mast"),
            optional_zero("mast_mass", "Mass of the mast and what stands on it.", "t", "m_m", "left out"),
            positive("mast_height", "Height of the mast head above the leg feet.", "m", "h"),
            positive("leg_base", "Distance from the mast foot to a leg foot, on the ground.", "m", "b"),
            Param(
                "leg_spread",
                "Angle between the two legs, seen from above.",
                unit="deg",
                symbol="ψ",
                default=90.0,
                default_reason="usual spread",
                hard_min=30.0,
                hard_max=150.0,
            ),
            Param(
                "slew_angle",
                "Direction of the boom. Zero: straight away from both legs. Positive: toward the side of leg 1.",
                unit="deg",
                symbol="α",
                default=0.0,
                default_reason="straight away from the legs",
                hard_min=-180.0,
                hard_max=180.0,
            ),
            positive("leg_weight", "Mass that already holds down one leg foot.", "t", "m_l", required=False),
            Param(
                "uplift_safety",
                "Safety against uplift of a leg foot.",
                symbol="ν",
                default=1.0,
                default_reason="none, take the value of your code",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("moment", "Tipping moment of load and boom.", "kN*m", "M"),
            Output("head_pull", "Horizontal pull at the mast head.", "kN", "H"),
            Output("first_leg", "Force in leg 1. Positive: tension.", "kN", "N_1"),
            Output("second_leg", "Force in leg 2.", "kN", "N_2"),
            Output("first_uplift", "Uplift at the foot of leg 1. Negative: it presses down.", "kN", "U_1"),
            Output("second_uplift", "Uplift at the foot of leg 2.", "kN", "U_2"),
            Output("mast_foot", "Load on the mast foot.", "kN", "P"),
            Output("largest_leg", "Largest force in a leg over all angles, tension or compression.", "kN", "N_max"),
            Output("largest_uplift", "Largest uplift or push at a leg foot.", "kN", "U_max"),
            Output("largest_mast", "Largest load on the mast foot.", "kN", "P_max"),
            Output("sill_force", "Largest force in a sill between mast foot and leg foot.", "kN", "N_s"),
            Output("ballast", "Ballast to add on each leg foot.", "t", "m_B"),
        ),
        formulas=(
            "M = g·(φ·m_Q·R + m_b·x_b), H = M/h",
            "H_1 = H·sin(ψ/2 − α)/sin ψ, H_2 = H·sin(ψ/2 + α)/sin ψ",
            "N_i = H_i·√(h² + b²)/b, U_i = H_i·h/b",
            "P = g·(φ·m_Q + m_b + m_m) + U_1 + U_2",
            "N_max = H·√(h² + b²)/(b·sin ψ), U_max = H·h/(b·sin ψ)",
            "P_max = g·(φ·m_Q + m_b + m_m) + H·h/(b·cos(ψ/2)), N_s = max(|H_1|, |H_2|)",
            "m_B = ν·U_max/g − m_l, not below zero",
        ),
        assumptions=(
            "The boom foot sits at the mast foot, and the topping ropes pull at the mast head.",
            "Legs and mast have pinned ends, both leg feet lie on the level of the mast foot, and sills take the horizontal forces.",
        ),
        limitations=(
            "The force of the hoist rope along mast and sill, wind and slewing forces are left out.",
            "The largest compression occurs with the boom above a leg. Stops often keep the boom away from there.",
            "Legs and mast under compression need a buckling check.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6301", "mechanical/K-6304", "mechanical/K-7013", "mechanical/K-2401"),
        formula=_formula,
    )
)
