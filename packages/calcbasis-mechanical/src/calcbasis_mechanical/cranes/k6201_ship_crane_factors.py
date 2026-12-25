"""mechanical/K-6201 — dynamic and duty coefficients of a ship crane (BV NR526)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BUREAU, GRAVITY, bureau, positive

CALC_ID = "mechanical/K-6201"
DUTY = {
    "harbour": {"I": 1.00, "II": 1.03, "III": 1.06, "IV": 1.20},
    "offshore": {"I": 1.00, "II": 1.06, "III": 1.12, "IV": 1.20},
}


def _formula(v, ctx):
    swl = v["safe_load"]
    if v["support"] == "rigid":
        stiff, least = 2.0, 0.25
    else:
        stiff, least = 1.0, 0.5 if swl <= 50.0 else (1.0 / 3.0 if swl >= 100.0 else (swl + 100.0) / (6.0 * swl))
    given = v["hoist_speed"] if v["hoist_speed"] is not None else least
    speed = min(max(given, least), 1.0)
    impact = 1.0 + 0.3 * stiff * speed
    duty = DUTY[v["service"]][v["duty_group"]]
    motion = v["vertical_factor"]
    if swl >= 160.0:
        ctx.warn("heavy_lift", "The rules ask for a separate agreement on the hoisting speed from 160 t.")
    return {
        "duty_factor": duty,
        "least_speed": least,
        "used_speed": speed,
        "hoist_factor": impact,
        "total_factor": duty * motion * impact,
        "design_load": duty * motion * impact * swl * GRAVITY,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hoisting factors of a ship crane",
        version="1.0.0",
        summary="Duty coefficient and dynamic hoisting coefficient of a crane on a ship or offshore unit from its duty group, hoisting speed and safe working load, by Bureau Veritas rules NR526.",
        keywords=(
            "ship crane dynamic factor hoisting speed",
            "offshore crane duty coefficient",
            "Bureau Veritas NR526 crane coefficients",
            "船用起重机 起升动载系数",
            "海上起重机 作业系数",
            "船级社 起重机 动载系数",
        ),
        inputs=(
            positive("safe_load", "Safe working load.", "t", "SWL", hard_max=10000.0),
            Param(
                "service",
                "harbour: lifts in port or in calm water. offshore: lifts at sea.",
                kind="choice",
                choices=("harbour", "offshore"),
                symbol="service",
            ),
            Param(
                "duty_group",
                "Duty group of the crane in the rules, from I for rare use to IV for the hardest use.",
                kind="choice",
                choices=("I", "II", "III", "IV"),
                symbol="group",
            ),
            Param(
                "support",
                "rope: jib held by ropes or hydraulic cylinders. rigid: gantry or overhead crane.",
                kind="choice",
                choices=("rope", "rigid"),
                symbol="support",
            ),
            Param(
                "hoist_speed",
                "Largest hoisting speed with the load. Empty: smallest speed of the rules.",
                unit="m/s",
                symbol="V_h",
                required=False,
                hard_min=0.0,
                hard_max=10.0,
            ),
            Param(
                "vertical_factor",
                "Factor for vertical ship motion on the load.",
                symbol="α_CZ",
                default=1.0,
                default_reason="harbour conditions",
                hard_min=1.0,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("duty_factor", "Duty coefficient.", "1", "ψ_0"),
            Output("least_speed", "Smallest speed that counts.", "m/s", "V_min"),
            Output("used_speed", "Speed used in the formula.", "m/s", "V"),
            Output("hoist_factor", "Dynamic hoisting coefficient.", "1", "ψ_CZ"),
            Output("total_factor", "All factors for the vertical load together.", "1", "k"),
            Output("design_load", "Vertical design force of the safe working load.", "kN", "S_Z"),
        ),
        formulas=(
            "ψ_0 = 1.00, 1.03, 1.06, 1.20 (harbour, group I to IV); 1.00, 1.06, 1.12, 1.20 (offshore)",
            "V_min = 0.50 (SWL ≤ 50 t), (SWL + 100)/(6·SWL), 0.333 (SWL ≥ 100 t); rigid: 0.25 m/s",
            "V = min[max(V_h, V_min), 1.0]",
            "ψ_CZ = 1 + 0.3·s·V, s = 1 (rope), s = 2 (rigid)",
            "k = ψ_0·α_CZ·ψ_CZ, S_Z = k·SWL·g",
        ),
        assumptions=(
            "V is in m/s and SWL in t in the formulas.",
            "Hook block and slings are part of the load, or their weight is added to it.",
        ),
        limitations=(
            BUREAU,
            "Lifts from another vessel at sea need the relative speed of the two vessels, which this page does not work out.",
            "The factor for ship motion comes from a motion study or the class society.",
            "Crane makers choose the duty group together with the class society.",
        ),
        sources=(
            bureau(
                "chapter 2, section 2, [1.2] and [2.1]",
                "Duty coefficients, hoisting coefficient, and the limits of the hoisting speed.",
            ),
        ),
        related=("mechanical/K-6202", "mechanical/K-6205", "mechanical/K-1201", "mechanical/K-6001"),
        formula=_formula,
    )
)
