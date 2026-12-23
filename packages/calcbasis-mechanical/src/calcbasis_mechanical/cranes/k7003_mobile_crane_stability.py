"""mechanical/K-7003 — stability and rated load of a mobile crane (ISO 4305)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, OLD_ISO, iso, optional_zero, positive

CALC_ID = "mechanical/K-7003"
FACTORS = {
    "outriggers_or_crawlers": (1.25, 1.1),
    "wheels": (1.33, 1.17),
    "travel_slow": (1.33, 1.17),
    "travel_fast": (1.5, 1.33),
}


def _formula(v, ctx):
    static, windy = FACTORS[v["support"]]
    arm = v["load_arm"]
    holding = v["crane_mass"] * GRAVITY * v["mass_arm"]
    head = v["jib_head_mass"]
    extra = v["wind_moment"] + v["inertia_moment"]
    tipping = holding / (arm * GRAVITY)
    first = (tipping - 0.1 * head) / static
    second = (tipping - extra / (arm * GRAVITY)) / windy
    rated = min(first, second)
    if rated <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the crane has no stable load at this reach.",
            hint="Shorten the reach or add counterweight.",
        )
    result = {
        "rated_load": rated,
        "static_load": first,
        "wind_load": second,
        "governing": 1.0 if first <= second else 2.0,
        "tipping_load": tipping,
        "tipping_share": 100.0 * rated / tipping,
        "holding_moment": holding,
    }
    load = v["load_mass"]
    if load is not None:
        use = max(static * load + 0.1 * head, windy * load + extra / (arm * GRAVITY)) / tipping
        result["utilization"] = 100.0 * use
        if use > 1.0 + 1e-9:
            ctx.warn("not_stable", "The load is above the stable load of ISO 4305.")
    base, back = v["support_distance"], v["backward_arm"]
    if (base is None) != (back is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: backward stability needs support_distance and backward_arm.",
            hint="Give both or none.",
        )
    if base is not None:
        if back >= base:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: backward_arm must be smaller than support_distance.",
                hint="Both count from the rear tipping line.",
            )
        share = 100.0 * back / base
        result["light_side_share"] = share
        if share < 15.0 * (1.0 - 1e-9):
            ctx.warn("backward_unstable", "Less than 15 % of the weight rests on the side under the jib.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stability and rated load of a mobile crane",
        version="1.0.0",
        summary="Largest stable load of a mobile crane at a reach, on outriggers, crawlers or wheels, from its tipping load with and without wind, and the weight share for backward stability, by ISO 4305.",
        keywords=(
            "mobile crane stability",
            "tipping load rated load",
            "1.25 P + 0.1 F",
            "crawler crane rated capacity stability",
            "backward stability 15 percent",
            "ISO 4305",
            "流动式起重机稳定性",
            "倾翻载荷 额定起重量",
        ),
        inputs=(
            Param(
                "support",
                "Standing on outriggers or crawlers, standing on wheels, or travelling with the load up to 0.4 m/s or faster.",
                kind="choice",
                choices=tuple(FACTORS),
                default="outriggers_or_crawlers",
                default_reason="usual lifting position",
            ),
            positive("crane_mass", "Mass of the crane with jib and counterweight, without load.", "t", "m_G"),
            positive("mass_arm", "Centre of this mass behind the tipping line, for this jib position.", "m", "a_G"),
            positive("load_arm", "Load beyond the tipping line.", "m", "a_P"),
            optional_zero("jib_head_mass", "Mass of the jib, referred to the jib head.", "t", "m_F", "not given"),
            optional_zero(
                "wind_moment", "Moment of the wind in service about the tipping line.", "kN*m", "M_w", "no wind"
            ),
            optional_zero(
                "inertia_moment",
                "Moment of the inertia forces about the tipping line. 0 for stepless controls.",
                "kN*m",
                "M_D",
                "stepless controls",
            ),
            positive("load_mass", "Load for a check, with hook block.", "t", "m_P", required=False),
            positive("support_distance", "Distance of front and rear tipping line.", "m", "b", required=False),
            positive(
                "backward_arm",
                "Shortest jib at its steepest, hook on the ground: centre of mass in front of the rear tipping line.",
                "m",
                "a_b",
                required=False,
            ),
        ),
        outputs=(
            Output("rated_load", "Largest load for stability.", "t", "m_R"),
            Output("utilization", "Given load: tipping over holding moment.", "percent", "η"),
            Output("tipping_load", "Load that just tips the crane, without wind.", "t", "m_tip"),
            Output("tipping_share", "Largest load over tipping load.", "percent", "κ"),
            Output("static_load", "Largest load without wind.", "t", "m_1"),
            Output("wind_load", "Largest load with wind and inertia.", "t", "m_2"),
            Output("governing", "Condition that counts: 1 without wind, 2 with wind.", "1", "i"),
            Output("holding_moment", "Holding moment of the crane mass.", "kN*m", "M_G"),
            Output("light_side_share", "Share of the crane weight on the side under the jib.", "percent", "s_b"),
        ),
        formulas=(
            "M_G = m_G·g·a_G, m_tip = M_G/(g·a_P)",
            "m_1 = (m_tip − 0.1·m_F)/k_1, k_1 = 1.25 on outriggers or crawlers, 1.33 on wheels or up to 0.4 m/s, 1.5 faster",
            "m_2 = (m_tip − (M_w + M_D)/(g·a_P))/k_2, k_2 = 1.1, 1.17, 1.33",
            "m_R = min(m_1, m_2), κ = m_R/m_tip",
            "η = max(k_1·m_P + 0.1·m_F, k_2·m_P + (M_w + M_D)/(g·a_P))/m_tip",
            "s_b = a_b/b ≥ 15 %",
        ),
        assumptions=("The crane stands on firm ground with a slope of at most 1 %.",),
        limitations=(
            OLD_ISO,
            "The strength of the jib, ropes and outriggers often limits the load more than stability. Always use the load chart of the maker.",
            "The load factors do not cover a load that swings, drops or is dragged, soft ground, or two cranes on one load.",
            "Backward stability must also hold with the longest jib and wind from the front. Over an end of a wheeled crane that is not a work area, 10 % is enough.",
        ),
        sources=(
            iso(
                "4305",
                1991,
                "Mobile cranes: Determination of stability",
                "IS 14469:1997",
                "is.14469.1997",
                "tables 1 and 2, clause 3.3",
                "Load factors, and the weight on the lighter side.",
            ),
        ),
        related=("mechanical/K-6001", "mechanical/K-6004", "mechanical/K-7002"),
        formula=_formula,
    )
)
