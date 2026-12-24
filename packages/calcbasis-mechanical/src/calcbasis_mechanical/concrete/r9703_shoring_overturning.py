"""mechanical/R-9703 — Overturning of a formwork shoring tower (GB 50666)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    statics,
)
from ._prestress import gb50666

CALC_ID = "mechanical/R-9703"


def _formula(v, ctx):
    wide, high = v["tower_width"], v["tower_height"]
    form, fresh = v["form_weight"], v["fresh_weight"]
    importance = v["importance"]
    ratio = high / wide
    arm = high / 2.0 if v["wind_arm"] is None else v["wind_arm"]
    if arm > 1.5 * high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: wind_arm is far above the tower.",
            hint="It is the height of the middle of the wind force above the ground.",
        )
    pump = 0.02 * (form + fresh)
    empty_push = importance * 1.4 * v["wind_force"] * arm
    full_push = importance * 1.4 * max(pump * high, v["wind_force"] * arm)
    empty_hold = 0.9 * form * wide / 2.0
    full_hold = 0.9 * (form + fresh) * wide / 2.0
    uses = 100.0 * empty_push / empty_hold, 100.0 * full_push / full_hold
    if max(uses) > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "tips_over", "The tower can tip over. Tie it to finished columns or walls, add guys, or make it wider."
        )
    if ratio > 3.0 * (1.0 + 1e-9):
        ctx.warn(
            "slender_tower",
            "The tower is more than three times as high as wide. Tie it to the building or widen its foot (4.3.10).",
        )
    return {
        "utilization": max(uses),
        "empty_utilization": uses[0],
        "casting_utilization": uses[1],
        "height_ratio": ratio,
        "pump_force": pump,
        "empty_overturning": empty_push,
        "empty_holding": empty_hold,
        "casting_overturning": full_push,
        "casting_holding": full_hold,
        "tie_force": max(empty_push - empty_hold, full_push - full_hold, 0.0) / high,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Overturning of a formwork shoring tower (GB 50666)",
        version="1.0.0",
        summary="Checks a shoring tower against tipping over before the concrete is cast, under wind, and while it is cast, under the extra side load of pumping, with the height to width rule, to GB 50666.",
        keywords=(
            "falsework",
            "shoring",
            "overturning",
            "height to width ratio",
            "wind load",
            "pumping load",
            "模板支架",
            "抗倾覆",
            "高宽比",
            "高支模",
            "附加水平荷载",
            "GB 50666",
        ),
        inputs=(
            positive("tower_width", "Smaller width of the tower, between its outer posts.", "m", "B"),
            positive("tower_height", "Height of the tower up to the form.", "m", "H"),
            positive("form_weight", "Weight of form and tower.", "kN", "G_1"),
            positive("fresh_weight", "Weight of the fresh concrete with its bars.", "kN", "G_2"),
            not_negative(
                "wind_force", "Wind force on form and tower, characteristic value for a 10-year wind.", "kN", "F_w"
            ),
            positive(
                "wind_arm",
                "Height of the wind force above the ground. Left out: half the height of the tower.",
                "m",
                "z_w",
                False,
            ),
            Param(
                "importance",
                "Importance factor: 0.9 for normal towers and 1.0 for important ones.",
                unit="1",
                symbol="γ_0",
                default=1.0,
                default_reason="the safe value",
                hard_min=0.9,
                hard_max=1.2,
            ),
        ),
        outputs=(
            Output("utilization", "Larger one of both states.", "percent", "η"),
            Output("empty_utilization", "Before casting.", "percent", "η_1"),
            Output("casting_utilization", "While casting.", "percent", "η_2"),
            Output("height_ratio", "Height over width.", "1", "λ"),
            Output("pump_force", "Extra side load at the top while casting.", "kN", "Q_3"),
            Output("empty_overturning", "Overturning moment before casting, with γ_0.", "kN*m", "M_o1"),
            Output("empty_holding", "Holding moment before casting.", "kN*m", "M_r1"),
            Output("casting_overturning", "Overturning moment while casting.", "kN*m", "M_o2"),
            Output("casting_holding", "Holding moment while casting.", "kN*m", "M_r2"),
            Output("tie_force", "Side force at the top that ties must take, 0 if none.", "kN", "F_t"),
        ),
        formulas=(
            "γ_0·M_o ≤ M_r",
            "Before casting: M_o1 = γ_0·1.4·F_w·z_w, M_r1 = 0.9·G_1·B/2",
            "While casting: M_o2 = γ_0·1.4·max(Q_3·H, F_w·z_w), M_r2 = 0.9·(G_1 + G_2)·B/2",
            "Q_3 = 0.02·(G_1 + G_2)",
            "λ = H/B ≤ 3",
            "F_t = max(M_o − M_r)/H",
        ),
        assumptions=(
            "The tower is stiff and tips about its outer posts. The weight stands in the middle.",
            "Wind and the extra side load do not act together, as in the load table of the code.",
            "The weight of people and tools is left out, as its factor is 0.",
        ),
        limitations=(
            "Follows GB 50666-2011. The code for the type of tower can ask for more.",
            "A slab with an overhang or a beam at the edge puts the weight off the middle. Then the real arms count.",
            "The basic wind pressure must be 0.20 kPa at least.",
            "The posts are a separate check (R-9702), and so is the ground.",
        ),
        sources=(
            gb50666("4.3.7, 4.3.10, 4.3.11, A.0.7, A.0.8", "Height rule, overturning, extra side load and wind."),
            statics,
        ),
        related=(
            "mechanical/R-9702",
            "mechanical/R-9701",
            "mechanical/R-9704",
        ),
        formula=_formula,
    )
)
