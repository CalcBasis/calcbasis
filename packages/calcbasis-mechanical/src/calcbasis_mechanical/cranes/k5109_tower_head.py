"""mechanical/K-5109 — legs of the head of a tower crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5109"


def _formula(v, ctx):
    height, ahead, behind = v["height"], v["front_foot"], v["rear_foot"]
    if ahead + behind <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: front and rear feet are at the same place.",
            hint="Measure both feet from the line below the top of the head.",
        )
    one, two = math.radians(v["front_angle"]), math.radians(v["rear_angle"])
    down = v["front_pull"] * math.sin(one) + v["rear_pull"] * math.sin(two) + v["head_mass"] * GRAVITY
    side = v["front_pull"] * math.cos(one) - v["rear_pull"] * math.cos(two)
    base = ahead + behind
    front = (side * height + down * behind) / base / 2.0
    rear = (down * ahead - side * height) / base / 2.0
    half = v["foot_width"] / 2.0
    long_front = math.sqrt(height**2 + ahead**2 + half**2)
    long_rear = math.sqrt(height**2 + behind**2 + half**2)
    result = {
        "side_pull": side,
        "down_force": down,
        "head_moment": side * height,
        "front_leg": front * long_front / height,
        "rear_leg": rear * long_rear / height,
        "front_foot_force": front,
        "rear_foot_force": rear,
        "balance_pull": v["front_pull"] * math.cos(one) / math.cos(two),
    }
    if rear < 0.0 or front < 0.0:
        ctx.warn("leg_in_tension", "One pair of legs pulls. Check its pins and bolts for tension.")
    if v["leg_area"] is not None:
        result["front_stress"] = result["front_leg"] * 10.0 / v["leg_area"]
        result["rear_stress"] = result["rear_leg"] * 10.0 / v["leg_area"]
    if v["leg_radius"] is not None:
        result["front_slenderness"] = long_front * 100.0 / v["leg_radius"]
        result["rear_slenderness"] = long_rear * 100.0 / v["leg_radius"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tower head of a hammerhead crane: leg forces",
        version="1.0.0",
        summary="Forces in the front and rear legs of a tower head that holds the ties of the jib and the counter-jib, with the forces on its feet and the pull that balances the head.",
        keywords=(
            "tower crane cathead leg force",
            "tower head tie rods apex",
            "tower top hammerhead crane A-frame",
            "塔帽 内力 塔机",
            "塔顶 拉杆 撑杆 受力",
            "塔吊 塔帽 主弦杆",
        ),
        inputs=(
            positive("front_pull", "Pull of the jib ties.", "kN", "T_1"),
            Param(
                "front_angle",
                "Angle of the jib ties below the level line, at the head.",
                unit="deg",
                symbol="α_1",
                hard_min=0.0,
                hard_max=85.0,
            ),
            positive("rear_pull", "Pull of the ties to the counter-jib.", "kN", "T_2"),
            Param(
                "rear_angle",
                "Angle of these ties below the level line, at the head.",
                unit="deg",
                symbol="α_2",
                hard_min=0.0,
                hard_max=85.0,
            ),
            positive("height", "Top of the head above its feet.", "m", "h"),
            Param("front_foot", "Front feet ahead of the top.", unit="m", symbol="x_1", hard_min=0.0),
            Param("rear_foot", "Rear feet behind the top.", unit="m", symbol="x_2", hard_min=0.0),
            positive("foot_width", "Distance between left and right feet.", "m", "b"),
            optional_zero("head_mass", "Mass that counts at the top.", "t", "m_h", "left out"),
            positive("leg_area", "Area of one leg.", "cm**2", "A", required=False),
            positive("leg_radius", "Radius of gyration of one leg.", "cm", "i", required=False),
        ),
        outputs=(
            Output("side_pull", "Level force at the top, positive toward the jib.", "kN", "H"),
            Output("down_force", "Force down at the top.", "kN", "V"),
            Output("head_moment", "Moment of the level force about the feet.", "kN*m", "M"),
            Output("front_leg", "Force in one front leg. Positive: compression.", "kN", "N_1"),
            Output("rear_leg", "Force in one rear leg. Negative: tension.", "kN", "N_2"),
            Output("front_foot_force", "Upright force at one front foot.", "kN", "P_1"),
            Output("rear_foot_force", "Upright force at one rear foot. Negative: it lifts.", "kN", "P_2"),
            Output("balance_pull", "Pull of the rear ties that leaves no level force.", "kN", "T_0"),
            Output("front_stress", "Stress in a front leg.", "MPa", "σ_1"),
            Output("rear_stress", "Stress in a rear leg.", "MPa", "σ_2"),
            Output("front_slenderness", "Slenderness of a front leg.", "1", "λ_1"),
            Output("rear_slenderness", "Slenderness of a rear leg.", "1", "λ_2"),
        ),
        formulas=(
            "H = T_1·cos α_1 − T_2·cos α_2, V = T_1·sin α_1 + T_2·sin α_2 + m_h·g, M = H·h",
            "P_1 = (H·h + V·x_2)/[2·(x_1 + x_2)], P_2 = (V·x_1 − H·h)/[2·(x_1 + x_2)]",
            "l_1 = √(h² + x_1² + b²/4), l_2 = √(h² + x_2² + b²/4)",
            "N_1 = P_1·l_1/h, N_2 = P_2·l_2/h, T_0 = T_1·cos α_1/cos α_2",
            "σ_1 = N_1/A, σ_2 = N_2/A, λ_1 = l_1/i, λ_2 = l_2/i",
        ),
        assumptions=(
            "Four straight legs run from the feet to one point at the top, and all ties pull at this point.",
            "Left and right side carry the same load.",
        ),
        limitations=(
            "Wind from the side and slewing add forces that differ between left and right.",
            "If the ties pull beside the point where the legs meet, the legs also bend.",
            "Check the legs for buckling, and the head without load and during erection as well.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-5101", "mechanical/K-5103", "mechanical/K-5106", "mechanical/K-5111"),
        formula=_formula,
    )
)
