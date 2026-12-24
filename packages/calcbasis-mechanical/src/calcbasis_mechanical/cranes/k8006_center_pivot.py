"""mechanical/K-8006 — roller turntable with center pivot and hook rollers."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-8006"


def _formula(v, ctx):
    front, back = v["front_distance"], v["rear_distance"]
    down, moment = v["vertical_force"], v["moment"]
    safety = down * front / moment
    fore = (down * back + moment) / (front + back)
    aft = down - fore
    hold = 0.0
    if aft < 0.0:
        if v["hold_down"] == "none":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the upper part tips over the front rollers, the safety is {safety:.2f}.",
                hint="Add ballast, or choose hook rollers or a center pivot that can hold the upper part down.",
            )
        if v["hold_down"] == "hooks":
            if v["hook_distance"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: 'hook_distance' is missing.",
                    hint="Give the distance of the hook rollers behind the axis.",
                )
            lever = v["hook_distance"]
        else:
            lever = 0.0
        hold = (moment - down * front) / (front + lever)
        fore, aft = down + hold, 0.0
        ctx.warn("held_down", "The rear rollers lift. Hook rollers or pivot hold the upper part down.")
    elif safety < v["safety"]:
        ctx.warn(
            "little_safety", "The rollers still carry all, but the safety against lifting is below the asked value."
        )
    result = {
        "lifting_safety": safety,
        "front_force": fore,
        "rear_force": aft,
        "hold_force": hold,
        "roller_load": fore / v["front_rollers"],
        "limit_moment": down * front,
        "missing_weight": max(0.0, v["safety"] * moment / front - down),
    }
    if v["pivot_diameter"] is not None:
        area = math.pi * v["pivot_diameter"] ** 2 / 4.0
        pull = hold if v["hold_down"] == "pivot" else 0.0
        stress, shear = pull * 1000.0 / area, v["side_force"] * 1000.0 / area
        result["pivot_tension"] = stress
        result["pivot_shear"] = shear
        result["pivot_stress"] = math.sqrt(stress**2 + 3.0 * shear**2)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Roller turntable with center pivot or hook rollers",
        version="1.0.0",
        summary="Roller loads of a crane whose upper part turns on rollers around a center pivot, the safety against lifting off, and the pull in hook rollers or pivot if the rear rollers lift.",
        keywords=(
            "center pivot crane roller load",
            "hook roller slewing crane",
            "roller turntable tipping",
            "中心枢轴 反滚轮",
            "滚轮式 回转支承 稳定",
            "老式挖掘机 起重机 转盘 滚轮",
        ),
        inputs=(
            Param(
                "hold_down",
                "What holds the upper part down: nothing, hook rollers below the ring, or the center pivot.",
                kind="choice",
                choices=("none", "hooks", "pivot"),
            ),
            positive("vertical_force", "Weight of the upper part with the load.", "kN", "V"),
            positive("moment", "Moment about the slewing axis, forward.", "kN*m", "M"),
            positive("front_distance", "Front rollers ahead of the axis, as the mean of their places.", "m", "a"),
            positive("rear_distance", "Rear rollers behind the axis.", "m", "b"),
            positive("front_rollers", "Number of front rollers that share the load.", None, "n"),
            positive("hook_distance", "Hook rollers behind the axis.", "m", "c", required=False),
            Param("safety", "Safety against lifting that you ask for.", symbol="ν", hard_min=1.0, hard_max=5.0),
            optional_zero("side_force", "Side force on the pivot.", "kN", "H", "left out"),
            positive("pivot_diameter", "Smallest diameter of the pivot.", "mm", "d", required=False),
        ),
        outputs=(
            Output("lifting_safety", "Safety against lifting of the rear rollers.", "1", "ν_K"),
            Output("front_force", "Load of all front rollers.", "kN", "R_v"),
            Output("rear_force", "Load of all rear rollers.", "kN", "R_h"),
            Output("hold_force", "Pull in hook rollers or pivot.", "kN", "Z"),
            Output("roller_load", "Load of one front roller.", "kN", "P"),
            Output("limit_moment", "Moment at which the rear rollers have no load left.", "kN*m", "M_1"),
            Output("missing_weight", "Weight on the axis that is missing for the asked safety.", "kN", "G_m"),
            Output("pivot_tension", "Tension in the pivot.", "MPa", "σ_z"),
            Output("pivot_shear", "Mean shear stress in the pivot.", "MPa", "τ"),
            Output("pivot_stress", "Both together.", "MPa", "σ_v"),
        ),
        formulas=(
            "M_1 = V·a, ν_K = M_1/M, G_m = ν·M/a − V",
            "M ≤ M_1: R_v = (V·b + M)/(a + b), R_h = V − R_v, Z = 0",
            "M > M_1: Z = (M − V·a)/(a + c), R_v = V + Z, R_h = 0, pivot: c = 0",
            "P = R_v/n",
            "σ_z = 4·Z/(π·d²), τ = 4·H/(π·d²), σ_v = √(σ_z² + 3·τ²)",
        ),
        assumptions=(
            "Front and rear rollers each act at one place, and the ring below them is stiff.",
            "Hook rollers and pivot have no play and start to pull when the rear rollers lift.",
        ),
        limitations=(
            "The moment changes its side without load. Check the turntable backward as well.",
            "The thread and the nut of a pivot are weaker than its shank. Changing pull also causes fatigue.",
            "Uneven rings put the load on fewer rollers than there are.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-8001", "mechanical/K-7001", "mechanical/K-7013", "mechanical/K-6103"),
        formula=_formula,
    )
)
