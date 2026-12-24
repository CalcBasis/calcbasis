"""mechanical/K-6307 — tower and anchor of a cable crane."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6307"


def _formula(v, ctx):
    pull, down = v["rope_pull"], math.radians(v["rope_angle"])
    slope = math.radians(v["stay_angle"])
    height = v["tower_height"]
    side = pull * math.cos(down) + v["wind_force"] * v["wind_height"] / height
    stay = side / math.cos(slope)
    lift = stay * math.sin(slope)
    own = v["tower_mass"] * GRAVITY
    foot = pull * math.sin(down) + lift + own
    grip, safe = v["friction"], v["safety"]
    heavy = safe * lift / GRAVITY
    slide = (lift + safe * side / grip) / GRAVITY
    result = {
        "head_force": side,
        "stay_force": stay,
        "tower_force": foot,
        "anchor_uplift": lift,
        "anchor_mass": max(heavy, slide),
    }
    if v["block_mass"] is not None:
        block = v["block_mass"] * GRAVITY
        result["uplift_safety"] = block / lift
        result["sliding_safety"] = max(0.0, grip * (block - lift) / side)
        if min(result["uplift_safety"], result["sliding_safety"]) < safe:
            ctx.warn("anchor_too_light", "The anchor block does not reach the safety against uplift or sliding.")
    if v["tower_inertia"] is not None and v["elastic_modulus"] is not None:
        euler = math.pi**2 * v["elastic_modulus"] * v["tower_inertia"] * 0.01 / height**2
        result["buckling_force"] = euler
        result["buckling_safety"] = euler / foot
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cable crane tower: stay, foot and anchor block",
        version="1.0.0",
        summary="Force in the back stay and at the foot of a hinged tower of a cable crane, and the mass of the anchor block against uplift and sliding.",
        keywords=(
            "cableway tower back stay force",
            "cable crane anchor block weight",
            "ropeway mast anchor uplift sliding",
            "缆索起重机 塔架 锚碇",
            "缆索吊 地锚 抗滑 抗拔",
            "索塔 背索 拉力",
        ),
        inputs=(
            positive("rope_pull", "Largest pull of all track ropes at the tower head.", "kN", "T"),
            Param(
                "rope_angle",
                "Angle of the ropes below the horizontal on the span side.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "stay_angle",
                "Angle of the back stay above the ground.",
                unit="deg",
                symbol="γ",
                hard_min=5.0,
                hard_max=75.0,
            ),
            positive("tower_height", "Height of the tower head above its hinge.", "m", "h"),
            optional_zero("tower_mass", "Mass of the tower.", "t", "m_t", "left out"),
            optional_zero("wind_force", "Wind on the tower toward the span.", "kN", "W", "no wind"),
            optional_zero("wind_height", "Its height above the hinge.", "m", "h_W", "at the hinge"),
            Param("friction", "Friction of the anchor block on the ground.", symbol="μ", hard_min=0.05, hard_max=1.0),
            Param(
                "safety",
                "Safety of the anchor against uplift and sliding, from your code.",
                symbol="ν",
                hard_min=1.0,
                hard_max=5.0,
            ),
            positive("block_mass", "Mass of an anchor block to check.", "t", "m_A", required=False),
            positive("tower_inertia", "Smallest second moment of area of the tower.", "cm**4", "I", required=False),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E", required=False),
        ),
        outputs=(
            Output("head_force", "Horizontal force at the head that the stay takes.", "kN", "H"),
            Output("stay_force", "Force in the back stay.", "kN", "S"),
            Output("tower_force", "Compression at the foot of the tower.", "kN", "N"),
            Output("anchor_uplift", "Uplift at the anchor.", "kN", "V_A"),
            Output("anchor_mass", "Least mass of the anchor block.", "t", "m_min"),
            Output("uplift_safety", "Safety of the given block against uplift.", "1", "ν_V"),
            Output("sliding_safety", "Safety of the given block against sliding.", "1", "ν_H"),
            Output("buckling_force", "Euler force of the tower with hinged ends.", "kN", "N_cr"),
            Output("buckling_safety", "Euler force over foot force.", "1", "ν_K"),
        ),
        formulas=(
            "H = T·cos β + W·h_W/h, S = H/cos γ, V_A = S·sin γ",
            "N = T·sin β + V_A + m_t·g",
            "m_min = max(ν·V_A, V_A + ν·H/μ)/g",
            "ν_V = m_A·g/V_A, ν_H = μ·(m_A·g − V_A)/H",
            "N_cr = π²·E·I/h², ν_K = N_cr/N",
        ),
        assumptions=(
            "The tower stands upright on a hinge, so only the back stay holds its head.",
            "The horizontal pull of the stay passes through the base of the block, which does not tip.",
        ),
        limitations=(
            "A stay above the base of the block can tip it. Check the block about its front edge.",
            "Earth in front of the block is left out, on the safe side.",
            "The tower also needs a check with bending, sideways guys and the wind across the span.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6304", "mechanical/K-6301", "mechanical/K-6306", "mechanical/K-7106"),
        formula=_formula,
    )
)
