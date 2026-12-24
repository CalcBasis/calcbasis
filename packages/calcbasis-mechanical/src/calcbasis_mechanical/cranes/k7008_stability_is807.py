"""mechanical/K-7008 — stability of cranes against tipping (IS 807)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import GRAVITY, INDIAN, STATICS, is807, optional_zero, positive

CALC_ID = "mechanical/K-7008"


def _formula(v, ctx):
    weight = v["crane_mass"] * GRAVITY
    front, rear, reach = v["front_arm"], v["rear_arm"], v["load_arm"]
    load = v["load_mass"] * GRAVITY
    wind, level, bare = v["service_wind_moment"], v["loaded_inertia_moment"], v["empty_inertia_moment"]
    ahead, back = weight * front, weight * rear
    lift = load * (reach + front + rear)
    cases = {
        "static": 1.5 * load * reach / ahead,
        "loaded": (1.35 * load * reach + level + wind) / ahead,
        "empty": (0.1 * lift + bare + wind) / back,
        "storm": 1.1 * v["storm_wind_moment"] / (weight * min(front, rear)),
        "sling": (0.3 * lift + bare + wind) / back,
    }
    order = list(cases)
    worst = max(order, key=lambda key: cases[key])
    if cases[worst] > 1.0 + 1e-9:
        ctx.warn("not_stable", "The tipping moment is larger than the holding moment.")
    room = min(ahead / 1.5, (ahead - level - wind) / 1.35)
    return {
        "utilization": 100.0 * cases[worst],
        "governing": 1.0 + order.index(worst),
        **{f"{key}_utilization": 100.0 * value for key, value in cases.items()},
        "front_moment": ahead,
        "rear_moment": back,
        "largest_load": max(room, 0.0) / (reach * GRAVITY),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crane stability against overturning (IS 807)",
        version="1.0.0",
        summary="Five tipping checks of a crane by table 21 of IS 807: static, dynamic with and without load, storm wind, and a sling that breaks, with the largest load at this reach.",
        keywords=(
            "IS 807 stability against overturning",
            "crane overturning breakage of sling",
            "table 21 stability requirements crane",
            "印度规范 起重机 抗倾覆",
            "吊索断裂 起重机 稳定",
            "起重机 静态 动态 暴风 稳定校核",
        ),
        inputs=(
            positive("crane_mass", "Mass of the crane with ballast, without load.", "t", "m_G"),
            positive("front_arm", "Centre of this mass behind the tipping line on the load side.", "m", "a_f"),
            positive("rear_arm", "Centre of this mass in front of the tipping line on the other side.", "m", "a_r"),
            positive("load_mass", "Safe working load.", "t", "m_P"),
            positive("load_arm", "Load beyond the tipping line.", "m", "a_P"),
            optional_zero(
                "loaded_inertia_moment",
                "Moment of two horizontal effects with load about the tipping line.",
                "kN*m",
                "M_D1",
                "none given",
            ),
            optional_zero(
                "empty_inertia_moment",
                "Moment of two horizontal effects without load about the rear tipping line.",
                "kN*m",
                "M_D2",
                "none given",
            ),
            optional_zero(
                "service_wind_moment",
                "Moment of the largest wind in service about the tipping line.",
                "kN*m",
                "M_w1",
                "no wind",
            ),
            optional_zero(
                "storm_wind_moment",
                "Moment of the storm wind about the tipping line.",
                "kN*m",
                "M_w2",
                "no wind",
            ),
        ),
        outputs=(
            Output("utilization", "Worst check, tipping over holding moment.", "percent", "η"),
            Output(
                "governing",
                "Check that counts: 1 static, 2 with load, 3 without load, 4 storm, 5 sling breaks.",
                "1",
                "i",
            ),
            Output("static_utilization", "Static check.", "percent", "η_1"),
            Output("loaded_utilization", "Dynamic check with load.", "percent", "η_2"),
            Output("empty_utilization", "Dynamic check without load.", "percent", "η_3"),
            Output("storm_utilization", "Storm wind.", "percent", "η_4"),
            Output("sling_utilization", "Sling breaks.", "percent", "η_5"),
            Output("front_moment", "Holding moment about the tipping line on the load side.", "kN*m", "M_f"),
            Output("rear_moment", "Holding moment about the tipping line on the other side.", "kN*m", "M_r"),
            Output("largest_load", "Largest load at this reach from checks 1 and 2.", "t", "m_max"),
        ),
        formulas=(
            "M_f = m_G·g·a_f, M_r = m_G·g·a_r",
            "η_1 = 1.5·m_P·g·a_P/M_f",
            "η_2 = (1.35·m_P·g·a_P + M_D1 + M_w1)/M_f",
            "η_3 = [0.1·m_P·g·(a_P + a_f + a_r) + M_D2 + M_w1]/M_r",
            "η_4 = 1.1·M_w2/min(M_f, M_r)",
            "η_5 = [0.3·m_P·g·(a_P + a_f + a_r) + M_D2 + M_w1]/M_r",
            "m_max = min[M_f/1.5, (M_f − M_D1 − M_w1)/1.35]/(g·a_P)",
        ),
        assumptions=(
            "The two tipping lines are parallel, and the ground or track is firm and level.",
            "A negative factor in table 21 means that this part of the load pulls the hook up and tips the crane backward.",
            "The wind moments are the same about both tipping lines.",
        ),
        limitations=(
            INDIAN,
            "Table 21 gives factors for the loads only. This page compares their moments with the full moment of the crane mass.",
            "IS 807 allows lower factors for the empty crane and the broken sling if a calculation proves them.",
            "Put a movable jib in its worst place for each check: far out for checks 1 and 2, pulled in for 3 to 5.",
            "Sliding, ground, foundation and anchors are separate checks.",
        ),
        sources=(
            is807("clause 10, table 21", "Loads and amplifying factors of the five stability checks."),
            STATICS,
        ),
        related=("mechanical/K-7002", "mechanical/K-7003", "mechanical/K-7001", "mechanical/K-7013"),
        formula=_formula,
    )
)
