"""mechanical/K-7015 — heel of a floating crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-7015"


def _formula(v, ctx):
    ship, load = v["ship_mass"], v["load_mass"]
    total = ship + load
    center = (ship * v["ship_center"] + load * v["head_height"]) / total
    stiff = v["metacenter"] - center - v["tank_moment"] / total
    if stiff <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the metacentric height is {stiff:.2f} m, so the pontoon turns over.",
            hint="Take less load, a lower boom or a wider pontoon.",
        )
    ballast = v["ballast_mass"] * v["ballast_place"]
    push = load * v["outreach"] - ballast
    heel = math.atan((push + v["wind_moment"] / GRAVITY) / (total * stiff))
    empty = v["metacenter"] - v["ship_center"] - v["tank_moment"] / ship
    result = {
        "metacentric_height": stiff,
        "heeling_moment": push * GRAVITY + v["wind_moment"],
        "heel": math.degrees(heel),
        "righting_moment": total * GRAVITY * stiff * math.sin(math.radians(1.0)),
        "head_shift": v["head_height"] * math.sin(heel),
        "level_ballast": load * v["outreach"] / v["ballast_place"] if v["ballast_place"] > 0.0 else None,
    }
    if empty > 0.0:
        rest = math.atan(-ballast / (ship * empty))
        result["empty_heel"] = math.degrees(rest)
        result["swing_back"] = math.degrees(2.0 * rest - heel)
    if v["pontoon_width"] is not None:
        sink = v["pontoon_width"] / 2.0 * math.tan(abs(heel))
        result["edge_sinks"] = sink
        if v["freeboard"] is not None:
            result["left_freeboard"] = v["freeboard"] - sink
            if sink >= v["freeboard"]:
                ctx.warn("deck_wet", "The deck edge goes under water. The heel is then larger than this value.")
    if v["heel_limit"] is not None and abs(math.degrees(heel)) > v["heel_limit"]:
        ctx.warn("heel_too_large", "The pontoon heels more than you allow.")
    return {k: x for k, x in result.items() if x is not None}


register(
    Calculation(
        id=CALC_ID,
        name="Heel of a floating crane",
        version="1.0.0",
        summary="Metacentric height and heel of a floating crane with a load on its hook, the ballast that levels it, the freeboard that is left, and the swing back if the load is lost.",
        keywords=(
            "floating crane stability heel angle",
            "crane barge metacentric height",
            "pontoon crane loss of load",
            "浮式起重机 稳性 横倾角",
            "浮吊 初稳性高",
            "起重船 倾侧力矩 压载",
        ),
        inputs=(
            positive("ship_mass", "Mass of pontoon, crane and ballast, without load.", "t", "D"),
            positive("ship_center", "Its center above the keel.", "m", "z_G"),
            positive("metacenter", "Metacenter above the keel, for the draft with load.", "m", "z_M"),
            optional_zero("tank_moment", "Free surface moment of all tanks.", "t*m", "m_f", "tanks full or empty"),
            positive("load_mass", "Mass on the hook.", "t", "m_Q"),
            positive("head_height", "Boom head above the keel.", "m", "z_Q"),
            Param("outreach", "Hook from the center line, to the side.", unit="m", symbol="y_Q", hard_min=0.0),
            optional_zero(
                "ballast_mass",
                "Ballast or counterweight on the other side, part of the pontoon mass.",
                "t",
                "m_B",
                "none",
            ),
            optional_zero("ballast_place", "Its center from the center line.", "m", "y_B", "in the middle"),
            optional_zero("wind_moment", "Heeling moment of the wind, toward the load.", "kN*m", "M_w", "no wind"),
            positive("pontoon_width", "Width of the pontoon.", "m", "B", required=False),
            positive("freeboard", "Freeboard with load, level.", "m", "F_b", required=False),
            positive("heel_limit", "Largest heel that you allow.", "deg", "θ_l", required=False),
        ),
        outputs=(
            Output("metacentric_height", "Metacentric height with load.", "m", "z_GM"),
            Output("heeling_moment", "Moment that heels the pontoon.", "kN*m", "M_K"),
            Output("heel", "Heel, positive toward the load.", "deg", "θ"),
            Output("righting_moment", "Righting moment for one degree of heel.", "kN*m", "M_1"),
            Output("head_shift", "The boom head moves outward by the heel.", "m", "Δy"),
            Output("level_ballast", "Ballast at its place that levels the pontoon with load.", "t", "m_0"),
            Output("empty_heel", "Heel at rest without load. Negative: to the other side.", "deg", "θ_0"),
            Output("swing_back", "Largest heel to the other side if the load falls, without damping.", "deg", "θ_1"),
            Output("edge_sinks", "The deck edge sinks by the heel.", "m", "s"),
            Output("left_freeboard", "Freeboard that is left at this edge.", "m", "F_1"),
        ),
        formulas=(
            "z_GM = z_M − (D·z_G + m_Q·z_Q)/(D + m_Q) − m_f/(D + m_Q)",
            "M_K = g·(m_Q·y_Q − m_B·y_B) + M_w, tan θ = M_K/[(D + m_Q)·g·z_GM]",
            "M_1 = (D + m_Q)·g·z_GM·sin 1°, Δy = z_Q·sin θ, m_0 = m_Q·y_Q/y_B",
            "tan θ_0 = −m_B·y_B/[D·(z_M − z_G) − m_f], θ_1 = 2·θ_0 − θ",
            "s = B/2·tan |θ|, F_1 = F_b − s",
        ),
        assumptions=(
            "The heel is small, up to about 10°, and the deck edge stays above water, so the metacenter stays in place.",
            "The load counts at the boom head, because the rope lets it hang straight down.",
        ),
        limitations=(
            "Waves, a swinging load and trim along the pontoon are left out.",
            "The metacenter comes from the hull lines or the stability book. Without load it lies a little elsewhere.",
            "Stability of a floating crane needs approval by the classification society.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-7001", "mechanical/K-7013", "mechanical/K-6207", "mechanical/K-7003"),
        formula=_formula,
    )
)
