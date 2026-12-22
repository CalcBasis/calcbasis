"""mechanical/G-8102 — peak floor acceleration from walking, JGJ 3-2010 appendix A."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g8110_jgj_floor_vibration_limits import MIN_FREQUENCY, acceleration_limit

CALC_ID = "mechanical/G-8102"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
G = 9.8  # m/s², A.0.2
# table A.0.2: walking force kN, damping ratio range; row of the limits in table 3.7.7
PLACES = {
    "residence_office_church": (0.30, 0.02, 0.05, "residence_office"),
    "mall": (0.30, 0.02, 0.02, "mall_corridor"),
    "indoor_footbridge": (0.42, 0.01, 0.02, "mall_corridor"),
    "outdoor_footbridge": (0.42, 0.01, 0.01, None),
}

JGJ_3 = Source(
    title="JGJ 3-2010, Technical specification for concrete structures of tall building (高层建筑混凝土结构技术规程)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="3.7.7 with table 3.7.7; A.0.2 and A.0.3, equations (A.0.2-1) to (A.0.3-2), table A.0.2",
    note="Simplified method for concrete and steel-concrete composite floors; the commentary names ATC Design Guide 1 "
    "(1999) as its origin. JGJ 99-2015 for tall steel buildings refers to it. Read from a public online copy with the "
    "images of the equations and tables on 2026-12-22. Text not reproduced.",
)


def _formula(v, ctx):
    p0, low, high, row = PLACES[v["place"]]
    fn = v["frequency"]
    out = {}
    damping = v["damping"]
    if damping is None:
        damping = low
    else:
        damping /= 100.0
        if not low * (1 - 1e-9) <= damping <= high * (1 + 1e-9):
            ctx.warn("damping_range", f"Table A.0.2 gives a damping ratio of {low * 100:g} to {high * 100:g} % here.")
    if v["effective_weight"] is not None:
        weight = v["effective_weight"]
    else:
        if v["floor_weight"] is None or v["span"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the weight that moves is not known. No result is returned.",
                hint="Give effective_weight, or floor_weight and span.",
            )
        width = (2.0 if v["beam_position"] == "interior" else 1.0) * v["span"]
        if v["floor_width"] is not None and width > v["floor_width"]:
            width = v["floor_width"]
            ctx.warn("width_limited", "The effective width is held to the width of the floor that you entered.")
        weight = v["floor_weight"] * width * v["span"]
        out["effective_width"] = width
    force = p0 * math.exp(-0.35 * fn)
    acceleration = force / (damping * weight) * G
    out |= {
        "acceleration": acceleration,
        "walking_force": force,
        "moving_weight": weight,
        "damping_used": damping * 100.0,
    }
    if fn < MIN_FREQUENCY:
        ctx.warn("low_frequency", f"The floor frequency {fn:g} Hz is below the 3 Hz that clause 3.7.7 asks for.")
    if row is not None:
        limit = acceleration_limit(fn, row)
        out |= {"acceleration_limit": limit, "ratio": acceleration / limit}
        if acceleration > limit * (1.0 + 1e-9):
            ctx.warn("comfort_exceeded", f"The peak acceleration is {acceleration / limit:.2f} times the limit.")
    else:
        ctx.warn("no_limit", "Table 3.7.7 has no limit for an outdoor footbridge; only the acceleration is returned.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Floor acceleration from walking (JGJ 3 appendix A)",
        version="1.0.0",
        summary=(
            "Peak vertical acceleration of a composite or concrete floor when a person walks on it, with the effective "
            "weight of the floor panel and the comfort limit, by JGJ 3-2010 appendix A and table 3.7.7."
        ),
        keywords=(
            "floor vibration walking",
            "walking induced acceleration",
            "peak floor acceleration",
            "effective floor weight vibration",
            "footfall vibration",
            "人行走 楼盖振动 加速度",
            "楼盖 阻抗有效重量",
            "JGJ 3 附录A 楼盖振动",
        ),
        inputs=(
            Param(
                "place",
                "Use of the floor: residence, office or church; shopping mall; indoor or outdoor footbridge.",
                kind="choice",
                choices=tuple(PLACES),
            ),
            Param(
                "frequency", "Vertical natural frequency of the floor.", unit="Hz", symbol="f_n", hard_max=20.0, **_POS
            ),
            Param(
                "damping",
                "Damping ratio. Leave out for the lowest value of table A.0.2. For offices and homes: 2 % without "
                "furniture, 3 % with furniture and few partitions, 5 % with full-height walls.",
                unit="percent",
                symbol="β",
                required=False,
                hard_max=20.0,
                **_POS,
            ),
            Param(
                "effective_weight",
                "Weight of the floor that moves, if you know it.",
                unit="kN",
                symbol="w",
                required=False,
                **_POS,
            ),
            Param(
                "floor_weight",
                "Dead load plus the live load that is really there: 0.55 kN/m² for offices, 0.3 kN/m² for homes.",
                unit="kPa",
                symbol="w_a",
                required=False,
                **_POS,
            ),
            Param("span", "Span of the beam.", unit="m", symbol="L", required=False, **_POS),
            Param(
                "beam_position",
                "Interior beam (C = 2) or edge beam (C = 1).",
                kind="choice",
                choices=("interior", "edge"),
                default="edge",
                default_reason="An edge beam moves less weight, which is on the safe side.",
            ),
            Param(
                "floor_width",
                "Width of the floor across the beams, if it is small. The effective width is not taken larger.",
                unit="m",
                symbol="B_max",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("acceleration", "Peak vertical acceleration.", "m/s**2", "a_p"),
            Output("acceleration_limit", "Limit for comfort at this frequency.", "m/s**2", "a_lim"),
            Output("ratio", "Acceleration over the limit.", "1"),
            Output("moving_weight", "Weight of the floor that moves.", "kN", "w", intermediate=True),
            Output("effective_width", "Width of the floor that moves.", "m", "B", intermediate=True),
            Output("walking_force", "Force of walking near the natural frequency.", "kN", "F_p", intermediate=True),
            Output("damping_used", "Damping ratio that was used.", "percent", "β", intermediate=True),
        ),
        formulas=(
            "a_p = F_p·g/(β·w)",
            "F_p = p_0·e^(−0.35·f_n)",
            "w = w_a·B·L",
            "B = C·L",
            "a_p ≤ a_lim",
        ),
        assumptions=(
            "p_0 is 0.3 kN for homes, offices, churches and malls and 0.42 kN for footbridges.",
            "The gravity acceleration is 9.8 m/s², as in the specification.",
        ),
        limitations=(
            "Not for light floors without a concrete slab, and not for dancing, sport or machines; see G-8106.",
            "The span and width are those of one beam. The movement of the girders is only in the frequency you enter.",
            "The specification prefers a time history analysis; this is its simplified formula.",
            "Holding the width to that of the floor is an own rule on the safe side.",
        ),
        sources=(JGJ_3,),
        related=("mechanical/G-8101", "mechanical/G-8110", "mechanical/G-8106"),
        formula=_formula,
    )
)
