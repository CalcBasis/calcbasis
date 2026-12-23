"""mechanical/K-7002 — stability of tower, gantry and jib cranes (ISO 4304)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import GRAVITY, OLD_ISO, iso, optional_zero, positive

CALC_ID = "mechanical/K-7002"


def _formula(v, ctx):
    weight = v["crane_mass"] * GRAVITY
    front, rear = v["front_arm"], v["rear_arm"]
    reach = v["load_arm"]
    load = v["load_mass"] * GRAVITY
    bare = (v["net_load_mass"] if v["net_load_mass"] is not None else v["load_mass"]) * GRAVITY
    service, storm, inertia = v["service_wind_moment"], v["storm_wind_moment"], v["inertia_moment"]
    ahead, back = weight * front, weight * rear
    storm_arm = weight * (v["storm_arm"] if v["storm_arm"] is not None else min(front, rear))
    cases = {
        "basic": 1.5 * load * reach / ahead,
        "dynamic": (1.3 * load * reach + service + inertia) / ahead,
        "storm": 1.2 * storm / storm_arm,
        "release": (0.2 * bare * (front + rear + reach) + service) / back,
        "backward": (service + inertia) / (0.9 * back),
    }
    order = list(cases)
    worst = max(order, key=lambda key: cases[key])
    if cases[worst] > 1.0 + 1e-9:
        ctx.warn("not_stable", "The tipping moment is larger than ISO 4304 allows.")
    result = {
        "utilization": 100.0 * cases[worst],
        "governing": 1.0 + order.index(worst),
        **{f"{key}_utilization": 100.0 * value for key, value in cases.items()},
        "stabilizing_moment": ahead,
    }
    room = min(ahead / 1.5, (ahead - service - inertia) / 1.3)
    result["largest_load"] = max(room, 0.0) / (reach * GRAVITY)
    result["tipping_load"] = ahead / (reach * GRAVITY)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stability of tower, gantry and jib cranes against tipping",
        version="1.0.0",
        summary="Tipping check of a crane that is not a mobile crane: basic, dynamic, storm wind, sudden release of the load, and backward stability, with the largest load for this reach, by ISO 4304.",
        keywords=(
            "crane stability against overturning",
            "tower crane tipping",
            "gantry crane overturning",
            "1.5 P stability crane",
            "ISO 4304",
            "起重机抗倾覆稳定性",
            "塔机抗倾覆",
            "突然卸载稳定性",
        ),
        inputs=(
            positive("crane_mass", "Mass of the crane with ballast, without load.", "t", "m_G"),
            positive("front_arm", "Centre of this mass behind the tipping line on the load side.", "m", "a_f"),
            positive("rear_arm", "Centre of this mass in front of the tipping line on the other side.", "m", "a_r"),
            positive("load_mass", "Rated load with the lifting gear that stays on the crane.", "t", "m_P"),
            positive("load_arm", "Load beyond the tipping line.", "m", "a_P"),
            positive(
                "net_load_mass",
                "Rated load without the lifting gear that stays on the crane, for the sudden release.",
                "t",
                "m_n",
                required=False,
            ),
            optional_zero(
                "service_wind_moment",
                "Moment of the wind in service about the tipping line.",
                "kN*m",
                "M_w1",
                "no wind",
            ),
            optional_zero(
                "storm_wind_moment",
                "Moment of the wind out of service about the tipping line.",
                "kN*m",
                "M_w2",
                "no wind",
            ),
            optional_zero(
                "inertia_moment",
                "Moment of the inertia or buffer forces about the tipping line.",
                "kN*m",
                "M_D",
                "none given",
            ),
            positive(
                "storm_arm",
                "Arm of the crane mass against the storm. Empty: the smaller of the two arms.",
                "m",
                "a_w",
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Worst case, tipping over holding moment.", "percent", "η"),
            Output(
                "governing", "Case that counts: 1 basic, 2 dynamic, 3 storm, 4 sudden release, 5 backward.", "1", "i"
            ),
            Output("basic_utilization", "Case I, basic stability.", "percent", "η_1"),
            Output("dynamic_utilization", "Case II, dynamic stability.", "percent", "η_2"),
            Output("storm_utilization", "Case III, storm wind.", "percent", "η_3"),
            Output("release_utilization", "Case IV, sudden release of the load.", "percent", "η_4"),
            Output("backward_utilization", "Backward stability in service without load.", "percent", "η_5"),
            Output("largest_load", "Largest load at this reach from cases I and II.", "t", "m_max"),
            Output("tipping_load", "Load that just tips the crane, without wind.", "t", "m_tip"),
            Output("stabilizing_moment", "Holding moment of the crane mass.", "kN*m", "M_G"),
        ),
        formulas=(
            "M_G = m_G·g·a_f",
            "η_1 = 1.5·m_P·g·a_P/M_G",
            "η_2 = (1.3·m_P·g·a_P + M_w1 + M_D)/M_G",
            "η_3 = 1.2·M_w2/(m_G·g·a_w)",
            "η_4 = (0.2·m_n·g·(a_f + a_r + a_P) + M_w1)/(m_G·g·a_r)",
            "η_5 = (M_w1 + M_D)/(0.9·m_G·g·a_r)",
            "m_max = min(M_G/1.5, (M_G − M_w1 − M_D)/1.3)/(g·a_P), m_tip = M_G/(g·a_P)",
        ),
        assumptions=(
            "The crane stands on firm, level ground or track, and its tipping lines are parallel.",
            "The wind moments are the same about both tipping lines.",
            "In the sudden release the load pulls up with 0.2 times its weight at the hook and tips the crane backward.",
        ),
        limitations=(
            OLD_ISO,
            "Not for mobile and floating cranes. For mobile cranes use the page on ISO 4305.",
            "The mass and its centre must match the position of the jib. For backward stability put all parts in their rearmost position.",
            "Earthquake, slope, uneven track and the bending of a tall crane must be added to the moments.",
            "Sliding and the strength of ground, foundation and anchors are separate checks.",
        ),
        sources=(
            iso(
                "4304",
                1987,
                "Cranes other than mobile and floating cranes: General requirements for stability",
                "IS 14468:1997",
                "is.14468.1997",
                "clause 3 with its table",
                "Load factors of the four cases and backward stability by the moment method.",
            ),
        ),
        related=("mechanical/K-7003", "mechanical/K-7101", "mechanical/K-1404"),
        formula=_formula,
    )
)
