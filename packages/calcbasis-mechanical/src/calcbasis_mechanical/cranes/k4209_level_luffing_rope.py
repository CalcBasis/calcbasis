"""mechanical/K-4209 — level luffing by rope that is let out while the boom rises."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-4209"

STEPS = 400


def _formula(v, ctx):
    boom, back, high = v["boom_length"], v["pulley_back"], v["pulley_height"]
    low, top, now = (math.radians(v[k]) for k in ("lowest_angle", "highest_angle", "angle"))
    if top <= low:
        raise CalcError("invalid_value", f"{CALC_ID}: the angles are in the wrong order.", hint="Raise highest_angle.")
    if not low <= now <= top:
        raise CalcError("invalid_value", f"{CALC_ID}: the boom angle is outside the range.", hint="Check angle.")
    ratio = v["guide_falls"] / v["hook_falls"]

    def far(angle):
        return math.hypot(boom * math.cos(angle) + back, boom * math.sin(angle) - high)

    def rise(angle):
        return boom * (math.sin(angle) - math.sin(low)) + ratio * (far(angle) - far(low))

    def slope(angle):  # rise of the hook for each radian
        turn = boom * (-back * math.sin(angle) - high * math.cos(angle)) / far(angle)
        return boom * math.cos(angle) + ratio * turn

    path = [rise(low + (top - low) * k / STEPS) for k in range(STEPS + 1)]
    steep = max((slope(low + (top - low) * k / STEPS) for k in range(STEPS + 1)), key=abs)
    taken = far(low) - far(top)
    out = {
        "hook_rise": rise(now),
        "height_spread": max(path) - min(path),
        "end_rise": path[-1],
        "radius": boom * math.cos(now),
        "head_rise": boom * (math.sin(now) - math.sin(low)),
        "rope_distance": far(now),
        "radius_change": boom * (math.cos(low) - math.cos(top)),
        "spread_ratio": 100.0 * (max(path) - min(path)) / (boom * (math.cos(low) - math.cos(top))),
    }
    if taken > 0.0:
        out["even_ratio"] = boom * (math.sin(top) - math.sin(low)) / taken
    if v["load_mass"] is not None:
        weight = v["load_mass"] * GRAVITY
        out |= {"luffing_moment": weight * slope(now), "largest_moment": abs(weight * steep)}
    if out["spread_ratio"] > v["spread_limit"] * (1.0 + 1e-9):
        ctx.warn("not_level", "The hook moves up and down more than the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Level luffing with a guide pulley for the hoist rope",
        version="1.0.0",
        summary="Height of the hook over the luffing range when the hoist rope also runs between the boom head and a pulley on the tower, the best ratio of rope falls and the moment that is left.",
        keywords=(
            "level luffing crane rope compensation",
            "hook height stays level while luffing",
            "compensating pulley luffing jib crane",
            "rope falls between boom head and tower",
            "水平变幅 补偿滑轮组",
            "变幅 吊钩 水平移动 起升绳 补偿",
            "补偿滑轮 位置 倍率",
            "变幅 过程 载荷 高度 变化",
        ),
        inputs=(
            positive("boom_length", "Length from boom hinge to boom head.", "m", "L"),
            Param(
                "lowest_angle",
                "Boom angle to the level at the largest radius.",
                unit="deg",
                symbol="θ_1",
                hard_min=0.0,
                hard_max=85.0,
            ),
            Param(
                "highest_angle",
                "Boom angle to the level at the smallest radius.",
                unit="deg",
                symbol="θ_2",
                hard_min=1.0,
                hard_max=89.0,
            ),
            Param("angle", "Boom angle for the single values.", unit="deg", symbol="θ", hard_min=0.0, hard_max=89.0),
            positive("pulley_height", "Height of the guide pulley above the boom hinge.", "m", "H"),
            Param(
                "pulley_back",
                "Distance of the guide pulley behind the boom hinge. Negative if it lies before the hinge.",
                unit="m",
                symbol="a",
                default=0.0,
                default_reason="above the hinge",
            ),
            Param(
                "guide_falls",
                "Rope falls between boom head and guide pulley.",
                symbol="i_c",
                whole=True,
                hard_min=1.0,
                hard_max=20.0,
            ),
            Param(
                "hook_falls", "Rope falls that carry the hook.", symbol="i_h", whole=True, hard_min=1.0, hard_max=20.0
            ),
            positive("load_mass", "Mass of load and hook block, for the moment.", "t", "m", required=False),
            positive(
                "spread_limit",
                "Allowed height difference in percent of the change of radius.",
                "percent",
                "k",
                default=3.0,
                default_reason="example, use the value of your order",
            ),
        ),
        outputs=(
            Output("height_spread", "Highest minus lowest place of the hook over the range.", "m", "Δz"),
            Output("spread_ratio", "This difference in percent of the change of radius.", "percent", "κ"),
            Output("hook_rise", "Hook at the angle θ above its height at the largest radius.", "m", "z"),
            Output("end_rise", "Hook at the smallest radius above its height at the largest radius.", "m", "z_2"),
            Output("even_ratio", "Ratio i_c/i_h that gives the same height at both ends.", "1", "r_0"),
            Output(
                "luffing_moment",
                "Moment of the load about the boom hinge that the luffing drive feels at θ. Positive if the hook rises with the boom.",
                "kN*m",
                "M",
            ),
            Output("largest_moment", "Largest amount of this moment over the range.", "kN*m", "M_max"),
            Output("radius", "Radius at the angle θ, from the hinge.", "m", "R"),
            Output("radius_change", "Change of radius over the range.", "m", "ΔR"),
            Output("head_rise", "Rise of the boom head up to θ.", "m", "y"),
            Output("rope_distance", "Distance from boom head to guide pulley at θ.", "m", "d"),
        ),
        formulas=(
            "d(θ) = √[(L·cos θ + a)² + (L·sin θ − H)²]",
            "y = L·(sin θ − sin θ_1), z = y − (i_c/i_h)·[d(θ_1) − d(θ)]",
            "Δz = max z − min z for θ_1 ≤ θ ≤ θ_2, ΔR = L·(cos θ_1 − cos θ_2), κ = Δz/ΔR",
            "r_0 = L·(sin θ_2 − sin θ_1)/[d(θ_1) − d(θ_2)]",
            "M = m·g·dz/dθ, dz/dθ = L·cos θ − (i_c/i_h)·L·(a·sin θ + H·cos θ)/d(θ), R = L·cos θ",
        ),
        assumptions=(
            "The hoist drum stands still while the boom moves.",
            "The load hangs straight down, and the pulleys are points without friction.",
            "The part of the rope that runs from the guide pulley to the drum keeps its length.",
        ),
        limitations=(
            "The size of the pulleys changes the rope length a little. Check the final layout on a drawing.",
            "The moment is for the load only. The weight of the boom needs its own balance.",
            "The rope between boom head and pulley also presses on the boom and loads the tower.",
            "The range is checked at 401 angles.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-4207",
            "mechanical/K-4206",
            "mechanical/K-4015",
            "mechanical/K-4208",
        ),
        formula=_formula,
    )
)
