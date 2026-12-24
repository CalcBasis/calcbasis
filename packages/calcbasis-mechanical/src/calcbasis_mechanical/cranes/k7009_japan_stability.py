"""mechanical/K-7009 — stability of a crane by the Japanese crane standard."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, JAPAN, STATICS, japan, optional_zero, positive

CALC_ID = "mechanical/K-7009"


def _formula(v, ctx):
    front, rear = v["front_lever"], v["rear_lever"]
    weight, load = v["crane_mass"] * GRAVITY, v["load_mass"] * GRAVITY
    first, second = (1.4, 1.1) if v["crane_use"] == "construction" else (1.6, 1.35)
    reach, extra = v["load_lever"], v["motion_moment"] + v["work_wind_moment"]
    hold, hold_back = weight * front, weight * rear
    recoil = 0.3 * load * (reach + front + rear)
    heavy = first * load * reach
    moving = second * load * reach + extra
    ratios = {"recoil_ratio": hold_back / recoil, "static_ratio": hold / heavy, "dynamic_ratio": hold / moving}
    out = {
        "front_hold": hold,
        "rear_hold": hold_back,
        "recoil_moment": recoil,
        "static_moment": heavy,
        "dynamic_moment": moving,
        **ratios,
    }
    if v["storm_moment"] > 0.0:
        out["storm_ratio"] = min(hold, hold_back) / v["storm_moment"]
        ratios["storm_ratio"] = out["storm_ratio"]
    out["smallest_ratio"] = min(ratios.values())
    most = min(
        hold_back / (0.3 * (reach + front + rear)),
        hold / (first * reach),
        (hold - extra) / (second * reach),
    )
    out["largest_load"] = max(most / GRAVITY, 0.0)
    if out["smallest_ratio"] < 1.0 - 1e-9:
        ctx.warn(
            "not_stable", "The crane does not meet the standard in at least one case. Add ballast or lower the load."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane stability (Japan)",
        version="1.0.0",
        summary="Stability of a crane in the four cases of the Japanese structural standard for cranes: load that springs back, overload, load with motion and wind, and storm wind without load.",
        keywords=(
            "Japanese crane standard stability",
            "crane tipping 1.6 times load",
            "crane stability construction crane 1.4",
            "日本 起重机 稳定度 倾翻",
            "クレーン構造規格 安定度",
            "日本规范 起重机 抗倾覆",
        ),
        inputs=(
            Param(
                "crane_use",
                "general: factors 1.6 and 1.35. construction: cranes for construction work, 1.4 and 1.1.",
                kind="choice",
                choices=("general", "construction"),
                symbol="use",
            ),
            positive("crane_mass", "Mass of the crane with ballast, without load.", "t", "m_G"),
            positive("front_lever", "Centre of this mass to the tipping line on the load side.", "m", "a"),
            positive("rear_lever", "Centre of this mass to the tipping line on the other side.", "m", "b"),
            positive("load_mass", "Rated load with the lifting device.", "t", "m_Q"),
            positive("load_lever", "Load beyond the tipping line on the load side.", "m", "R"),
            optional_zero("motion_moment", "Tipping moment of the horizontal inertia forces.", "kN*m", "M_H", "none"),
            optional_zero("work_wind_moment", "Tipping moment of the wind at work.", "kN*m", "M_W", "indoors"),
            optional_zero(
                "storm_moment", "Tipping moment of storm wind on the crane without load.", "kN*m", "M_S", "indoors"
            ),
        ),
        outputs=(
            Output("front_hold", "Moment of the crane weight about the front tipping line.", "kN*m", "M_f"),
            Output("rear_hold", "Moment of the crane weight about the rear tipping line.", "kN*m", "M_r"),
            Output("recoil_moment", "Case 1: tipping moment to the rear when the load springs back.", "kN*m", "M_1"),
            Output("static_moment", "Case 2: tipping moment with overload.", "kN*m", "M_2"),
            Output("dynamic_moment", "Case 3: tipping moment with motion and wind.", "kN*m", "M_3"),
            Output("recoil_ratio", "Holding moment over tipping moment in case 1.", "1", "ν_1"),
            Output("static_ratio", "Holding moment over tipping moment in case 2.", "1", "ν_2"),
            Output("dynamic_ratio", "Holding moment over tipping moment in case 3.", "1", "ν_3"),
            Output("storm_ratio", "Holding moment over tipping moment in a storm.", "1", "ν_4"),
            Output("smallest_ratio", "Smallest of these. It must be 1 or more.", "1", "ν"),
            Output("largest_load", "Largest load with lifting device for cases 1 to 3.", "t", "m_max"),
        ),
        formulas=(
            "M_f = m_G·g·a, M_r = m_G·g·b",
            "M_1 = 0.3·m_Q·g·(R + a + b)",
            "M_2 = 1.6·m_Q·g·R; construction cranes 1.4",
            "M_3 = 1.35·m_Q·g·R + M_H + M_W; construction cranes 1.1",
            "ν_1 = M_r/M_1, ν_2 = M_f/M_2, ν_3 = M_f/M_3, ν_4 = min(M_f, M_r)/M_S, ν = min(ν_i)",
            "g·m_max = min{M_r/[0.3·(R + a + b)], M_f/(1.6·R), (M_f − M_H − M_W)/(1.35·R)}; construction 1.4 and 1.1",
        ),
        assumptions=(
            "The load hangs outside the front tipping line, and the ground does not give way.",
            "In case 1 the load pulls up with 30 percent of its weight, and the crane tips to the rear.",
            "In a storm the wind comes from the worse side.",
        ),
        limitations=(
            JAPAN,
            "Place movable parts and ballast for the worst case. That can be another position for each case.",
            "Mobile cranes and cable cranes have their own rules.",
            "Outdoor cranes need the storm check. Without a storm moment this page leaves it out.",
        ),
        sources=(
            japan("article 15", "Cases and load factors for stability."),
            STATICS,
        ),
        related=("mechanical/K-7001", "mechanical/K-7003", "mechanical/K-1409", "mechanical/K-7011"),
        formula=_formula,
    )
)
