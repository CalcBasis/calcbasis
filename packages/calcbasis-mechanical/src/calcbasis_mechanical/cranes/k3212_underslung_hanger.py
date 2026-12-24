"""mechanical/K-3212 — runway of an underslung crane and its hangers."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3212"


def _formula(v, ctx):
    wheel, gap = v["load_factor"] * v["wheel_load"], v["wheel_distance"]
    long, short = max(v["left_span"], v["right_span"]), min(v["left_span"], v["right_span"])
    line = v["line_mass"] * GRAVITY / 1000.0
    hanger = wheel * (1.0 + max(0.0, 1.0 - gap / long)) + line * (long + short) / 2.0
    pair = wheel * (long - gap / 2.0) ** 2 / (2.0 * long) if gap < long else 0.0
    moment = max(wheel * long / 4.0, pair) + line * long**2 / 8.0
    side, angle = v["side_force"], math.radians(v["rod_angle"])
    result = {"hanger_load": hanger, "span_moment": moment}
    if angle > 0.0:
        half, push = hanger / (2.0 * math.cos(angle)), side / (2.0 * math.sin(angle))
        rod, least = half + push, half - push
        if least < 0.0:
            ctx.warn("rod_slack", "The side force makes one of the two rods slack. Use a wider angle or a side brace.")
    else:
        rod = least = math.hypot(hanger, side) / 2.0
        result["swing_angle"] = math.degrees(math.atan2(side, hanger))
    result |= {"largest_rod": rod, "least_rod": least}
    if v["rod_area"] is not None:
        result["rod_stress"] = rod * 1000.0 / v["rod_area"]
    if v["beam_modulus"] is not None:
        result["beam_stress"] = moment * 1000.0 / v["beam_modulus"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Underslung crane runway: hanger loads",
        version="1.0.0",
        summary="Largest load on a hanger of an underslung crane runway from two wheels or trolleys, the force in its two rods with a side force, and the moment in the runway beam.",
        keywords=(
            "underslung crane runway hanger load",
            "suspended crane track suspension rod force",
            "monorail hanger reaction two trolleys",
            "悬挂起重机 轨道 吊点 反力",
            "悬挂单梁 吊杆 受力",
            "KBK 轨道 吊点载荷",
        ),
        inputs=(
            positive("wheel_load", "Largest load of one trolley or wheel pair on the runway.", "kN", "P"),
            positive("wheel_distance", "Distance between the two trolleys on this runway.", "m", "s"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("left_span", "Distance to the next hanger on the left.", "m", "l_1"),
            positive("right_span", "Distance to the next hanger on the right.", "m", "l_2"),
            optional_zero("line_mass", "Mass of the runway per metre.", "kg/m", "w", "left out"),
            optional_zero("side_force", "Force across the runway at this hanger.", "kN", "H", "no side force"),
            Param(
                "rod_angle",
                "Angle of each of the two rods from the vertical, spread across the runway.",
                unit="deg",
                symbol="γ",
                default=0.0,
                default_reason="two rods side by side, free to swing",
                hard_min=0.0,
                hard_max=75.0,
            ),
            positive("rod_area", "Stress area of one rod.", "mm**2", "A", required=False),
            positive("beam_modulus", "Section modulus of the runway beam.", "cm**3", "W", required=False),
        ),
        outputs=(
            Output("hanger_load", "Largest load on the hanger.", "kN", "R"),
            Output("span_moment", "Largest moment in the longer span.", "kN*m", "M"),
            Output("largest_rod", "Largest force in a rod.", "kN", "N_1"),
            Output("least_rod", "Force in the other rod at the same time.", "kN", "N_2"),
            Output("swing_angle", "Angle to which vertical rods swing.", "deg", "θ"),
            Output("rod_stress", "Stress in the rod with the larger force.", "MPa", "σ_1"),
            Output("beam_stress", "Bending stress in the runway beam.", "MPa", "σ_2"),
        ),
        formulas=(
            "l = max(l_1, l_2), R = φ·P·[1 + max(0, 1 − s/l)] + w·g·(l_1 + l_2)/2",
            "M = max[φ·P·l/4, φ·P·(l − s/2)²/(2·l) if s < l] + w·g·l²/8",
            "Spread rods: N_1 = R/(2·cos γ) + H/(2·sin γ), N_2 = R/(2·cos γ) − H/(2·sin γ)",
            "Vertical rods: N_1 = N_2 = √(R² + H²)/2, tan θ = H/R",
            "σ_1 = N_1/A, σ_2 = M/W",
        ),
        assumptions=(
            "The runway has a joint at each hanger, so every span is a simple beam.",
            "Both trolleys carry the same load, and no third one stands on the two spans.",
            "The moments of wheels and own mass are added, although their places differ a little.",
        ),
        limitations=(
            "A runway that passes over the hangers without a joint loads some hangers more, up to about a quarter in common cases with even spans. Check it as a continuous beam.",
            "Bending of the lower flange by the wheels needs its own check.",
            "Forces along the runway need a brace. The rods do not take them.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-8209", "mechanical/K-4306", "mechanical/K-3305"),
        formula=_formula,
    )
)
