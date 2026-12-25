"""mechanical/K-6207 — load on two ropes from two boom heads."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-6207"


def _formula(v, ctx):
    gap, near = v["head_distance"], v["hook_place"]
    if not 0.0 < near < gap:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hook must hang between both boom heads.",
            hint="Measure its place from the first boom head, along the level line to the second one.",
        )
    first, second = v["hook_depth"], v["hook_depth"] + v["height_difference"]
    if second <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hook is above the second boom head.",
            hint="Lower the hook or check the height difference of the heads.",
        )
    far = gap - near
    weight = v["load_factor"] * v["load_mass"] * GRAVITY
    side = weight / (first / near + second / far)
    one, two = side * math.hypot(near, first) / near, side * math.hypot(far, second) / far
    angle = math.degrees(math.atan2(near, first) + math.atan2(far, second))
    if angle > v["angle_limit"]:
        ctx.warn(
            "angle_too_wide", "The ropes spread wider than the limit. Lower the hook or bring the boom heads closer."
        )
    result = {
        "side_pull": side,
        "first_rope": one,
        "second_rope": two,
        "rope_ratio": max(one, two) / weight,
        "rope_angle": angle,
        "first_vertical": side * first / near,
        "second_vertical": side * second / far,
    }
    if v["rope_limit"] is not None:
        result["largest_load"] = v["load_mass"] * v["rope_limit"] / max(one, two)
        if max(one, two) > v["rope_limit"]:
            ctx.warn("rope_overloaded", "A rope pulls more than you allow.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Two boom heads and one hook: rope forces",
        version="1.0.0",
        summary="Pull in both ropes when one hook hangs from two boom heads, as on ships with two fixed derricks, with the angle between the ropes and the side pull on the boom heads.",
        keywords=(
            "union purchase derrick rope tension",
            "two derricks one hook",
            "ship derrick included angle",
            "双吊杆 联合作业 张力",
            "双杆作业 吊货索 夹角",
            "船用吊杆 双吊杆 受力",
        ),
        inputs=(
            positive("load_mass", "Mass of load and hook.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("head_distance", "Level distance between the boom heads.", "m", "l"),
            positive("hook_place", "Hook from the first boom head, level.", "m", "x"),
            positive("hook_depth", "Hook below the first boom head.", "m", "h_1"),
            Param(
                "height_difference",
                "Second boom head above the first one. Negative: below it.",
                unit="m",
                symbol="Δ",
                default=0.0,
                default_reason="same height",
            ),
            Param(
                "angle_limit",
                "Widest angle between the ropes that you allow.",
                unit="deg",
                symbol="β_l",
                default=120.0,
                default_reason="each rope then pulls as much as the load weighs",
                hard_min=10.0,
                hard_max=175.0,
            ),
            positive("rope_limit", "Largest pull that you allow in a rope.", "kN", "S_a", required=False),
        ),
        outputs=(
            Output("side_pull", "Side pull on each boom head.", "kN", "H"),
            Output("first_rope", "Pull in the rope to the first boom.", "kN", "S_1"),
            Output("second_rope", "Pull in the rope to the second boom.", "kN", "S_2"),
            Output("rope_ratio", "Larger pull over the weight of the load.", "1", "k"),
            Output("rope_angle", "Angle between the ropes.", "deg", "β"),
            Output("first_vertical", "Weight on the first boom head.", "kN", "V_1"),
            Output("second_vertical", "Weight on the second boom head.", "kN", "V_2"),
            Output("largest_load", "Largest mass at this place for the allowed pull.", "t", "m_max"),
        ),
        formulas=(
            "h_2 = h_1 + Δ, F = φ·m_Q·g",
            "H = F/[h_1/x + h_2/(l − x)]",
            "S_1 = H·√(x² + h_1²)/x, S_2 = H·√((l − x)² + h_2²)/(l − x)",
            "V_1 = H·h_1/x, V_2 = H·h_2/(l − x), k = max(S_1, S_2)/F",
            "β = atan(x/h_1) + atan((l − x)/h_2)",
            "m_max = m_Q·S_a/max(S_1, S_2)",
        ),
        assumptions=(
            "Both ropes are straight and meet at the hook. The load hangs at rest.",
            "The boom heads do not move.",
        ),
        limitations=(
            "Check the whole way of the hook. The ropes pull hardest where they are flattest.",
            "Preventer guys and topping lifts of the booms need their own check with these forces.",
            "Ship motion and heel are left out. Rules of the classification society set the allowed values.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6012", "mechanical/K-6303", "mechanical/K-6304", "mechanical/K-6301"),
        formula=_formula,
    )
)
