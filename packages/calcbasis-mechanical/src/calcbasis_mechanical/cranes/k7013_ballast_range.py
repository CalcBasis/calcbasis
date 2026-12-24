"""mechanical/K-7013 — ballast of a mobile or rail crane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-7013"


def _formula(v, ctx):
    front, rear, arm = v["front_edge"], v["rear_edge"], v["ballast_radius"]
    weight = v["crane_weight"]
    tip = v["load"] * (v["load_radius"] - front)
    if tip <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load hangs inside the front edge and cannot tip the crane.",
            hint="load_radius must be larger than front_edge.",
        )
    ahead = v["front_factor"] * (tip + v["front_moment"])
    hold = weight * (front - v["center_working"])
    least = max(0.0, (ahead - hold) / (front + arm))
    back_hold = weight * (rear + v["center_raised"])
    if back_hold <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the crane falls backward even without ballast.",
            hint="Check center_raised. Negative values lie behind the slew axis.",
        )
    ballast = v["ballast"] if v["ballast"] is not None else least
    out = {
        "least_ballast": least,
        "front_safety": (hold + ballast * (front + arm)) / (tip + v["front_moment"]),
        "tipping_moment": tip + v["front_moment"],
    }
    behind = arm - rear
    push = max(ballast * behind, 0.0) + v["back_moment"]
    if push > 0.0:
        out["back_safety"] = (back_hold + max(-ballast * behind, 0.0)) / push
    if behind > 0.0:
        most = (back_hold / v["back_factor"] - v["back_moment"]) / behind
        out["most_ballast"] = most
        out["margin"] = most - least
        if most < least:
            ctx.warn(
                "no_ballast_fits", "No ballast holds the crane in both directions. Use a wider base or a smaller load."
            )
    if out["front_safety"] < v["front_factor"] * (1.0 - 1e-9):
        ctx.warn("tips_forward", "With this ballast the crane has too little safety against tipping forward.")
    if "back_safety" in out and out["back_safety"] < v["back_factor"] * (1.0 - 1e-9):
        ctx.warn("tips_backward", "With this ballast the crane has too little safety against tipping backward.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane ballast: least and most weight",
        version="1.0.0",
        summary="Least ballast that keeps a loaded crane from tipping forward, and the most it may carry without falling backward when empty.",
        keywords=(
            "crane ballast weight",
            "mobile crane counterweight range",
            "backward stability ballast",
            "tipping forward backward crane",
            "起重机 压重",
            "平衡重 前后稳定",
            "履带吊 配重 后倾",
        ),
        inputs=(
            positive("crane_weight", "Weight of the crane without ballast and load, with the boom.", "kN", "G"),
            Param(
                "center_working",
                "Center of this weight from the slew axis, boom at the working radius. Positive toward the load.",
                unit="m",
                symbol="x_1",
            ),
            Param(
                "center_raised",
                "The same with the empty boom at its steepest. Positive toward the boom.",
                unit="m",
                symbol="x_2",
            ),
            positive("front_edge", "Tipping edge in front, from the slew axis.", "m", "a"),
            positive("rear_edge", "Tipping edge behind, from the slew axis.", "m", "b"),
            positive("ballast_radius", "Center of the ballast behind the slew axis.", "m", "x_B"),
            positive("load", "Load with hook block and slings.", "kN", "P"),
            positive("load_radius", "Radius of the load from the slew axis.", "m", "R"),
            Param(
                "front_factor",
                "Safety against tipping forward, from your crane code.",
                symbol="ν_f",
                hard_min=1.0,
            ),
            Param(
                "back_factor",
                "Safety against falling backward, from your crane code.",
                symbol="ν_b",
                hard_min=1.0,
            ),
            optional_zero(
                "front_moment", "Moment from wind and inertia forward, about the front edge.", "kN*m", "M_f", "none"
            ),
            optional_zero("back_moment", "Moment from wind backward, about the rear edge.", "kN*m", "M_b", "none"),
            positive("ballast", "Ballast you plan. Empty: the least ballast.", "kN", "B", required=False),
        ),
        outputs=(
            Output("least_ballast", "Least ballast for the load.", "kN", "B_min"),
            Output(
                "most_ballast",
                "Most ballast for the empty crane. Not given when the ballast lies inside the rear edge.",
                "kN",
                "B_max",
            ),
            Output("margin", "Difference between both.", "kN", "ΔB"),
            Output("front_safety", "Safety against tipping forward with the planned ballast.", "1", "S_f"),
            Output("back_safety", "Safety against falling backward with the planned ballast.", "1", "S_b"),
            Output("tipping_moment", "Moment that tips the crane forward.", "kN*m", "M_t"),
        ),
        formulas=(
            "M_t = P·(R − a) + M_f",
            "B_min = [ν_f·M_t − G·(a − x_1)]/(a + x_B), at least 0",
            "B_max = [G·(b + x_2)/ν_b − M_b]/(x_B − b), only for x_B > b",
            "ΔB = B_max − B_min",
            "S_f = [G·(a − x_1) + B·(a + x_B)]/M_t",
            "S_b = G·(b + x_2)/[B·(x_B − b) + M_b]",
        ),
        assumptions=(
            "The crane stands level on firm ground and tips as one rigid body.",
            "Safety means the holding moment divided by the tipping moment about the same edge.",
        ),
        limitations=(
            "Some codes put factors on each load, or limit the load to a part of the tipping load. Then use their rule.",
            "Check every direction of the boom: the edge at the side is often nearer than the one in front.",
            "The strength of the crane can limit the load before it tips.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-7002", "mechanical/K-7003", "mechanical/K-5108"),
        formula=_formula,
    )
)
