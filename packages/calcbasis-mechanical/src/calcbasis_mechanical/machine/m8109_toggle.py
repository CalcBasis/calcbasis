"""mechanical/M-8109 — toggle mechanism: force ratio with friction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import positive
from ._linkage import LEVERS

CALC_ID = "mechanical/M-8109"


def _formula(v, ctx):
    one, two, height = v["first_link"], v["second_link"], v["knee_height"]
    two = one if two is None else two
    if height >= min(one, two):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a knee height of {height:g} mm does not fit the links.",
            hint=f"It has to be smaller than the shorter link, {min(one, two):g} mm.",
        )
    circle = v["pin_friction"] * v["pin_diameter"]
    if circle >= min(one, two):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pins are too large for the links.",
            hint="Friction coefficient times pin diameter has to be smaller than the shorter link.",
        )
    slide = v["guide_friction"]
    alpha, beta = math.asin(height / one), math.asin(height / two)
    lean_one, lean_two = alpha + math.asin(circle / one), beta + math.asin(circle / two)
    ideal = 1.0 / (math.tan(alpha) + math.tan(beta))
    real = (1.0 - slide * math.tan(lean_two)) / (math.tan(lean_one) + math.tan(lean_two))
    if real <= 0.0 or max(lean_one, lean_two) >= math.pi / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: friction holds the toggle at this position; the force does not reach the slider.",
            hint="Use a smaller knee height, less friction or longer links.",
        )
    if v["knee_force"] is not None and v["press_force"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: knee_force and press_force are both given.",
            hint="Give only one of them; the other one is calculated.",
        )
    result = {
        "first_angle": math.degrees(alpha),
        "second_angle": math.degrees(beta),
        "ideal_ratio": ideal,
        "force_ratio": real,
        "efficiency": real / ideal,
        "remaining_travel": one * (1.0 - math.cos(alpha)) + two * (1.0 - math.cos(beta)),
        "limit_ratio": 1.0
        / (math.tan(math.asin(circle / one)) + math.tan(math.asin(circle / two)))
        * (1.0 - slide * circle / math.sqrt(two**2 - circle**2))
        if circle > 0.0
        else None,
    }
    force = v["knee_force"] if v["knee_force"] is not None else None
    if v["press_force"] is not None:
        force = v["press_force"] / real
        result["required_knee_force"] = force
    if force is not None:
        along = force / (math.tan(lean_one) + math.tan(lean_two))
        if v["press_force"] is None:
            result["reached_press_force"] = force * real
        result["first_link_force"] = along / math.cos(lean_one)
        result["second_link_force"] = along / math.cos(lean_two)
        result["side_force"] = along * math.tan(lean_two)
    if circle > 0.0 and alpha + beta <= math.asin(circle / one) + math.asin(circle / two):
        ctx.warn("self_holding", "Friction in the pins holds the toggle here even without the knee force.")
    return {key: value for key, value in result.items() if value is not None}


register(
    Calculation(
        id=CALC_ID,
        name="Toggle mechanism: force ratio",
        version="1.0.0",
        summary="Press force of a toggle from the force at the knee, with friction in the pins and the guide, and forces in the links.",
        keywords=(
            "toggle mechanism",
            "toggle clamp",
            "toggle press",
            "knuckle joint press",
            "肘杆机构",
            "增力机构",
            "肘杆压力机",
            "增力比",
        ),
        inputs=(
            positive("first_link", "Length of the link at the fixed pivot.", "mm", "l_1"),
            positive(
                "second_link",
                "Length of the link at the slider. Left out, both links have the same length.",
                "mm",
                "l_2",
                required=False,
            ),
            positive("knee_height", "Distance of the knee from the line between the outer pins.", "mm", "h"),
            Param(
                "pin_diameter",
                "Diameter of the pins.",
                unit="mm",
                symbol="d",
                default=0.0,
                default_reason="friction in the pins not counted",
                hard_min=0.0,
            ),
            Param(
                "pin_friction",
                "Friction coefficient in the pins.",
                symbol="μ",
                default=0.0,
                default_reason="friction in the pins not counted",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "guide_friction",
                "Friction coefficient of the slider in its guide.",
                symbol="μ_G",
                default=0.0,
                default_reason="friction in the guide not counted",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "knee_force", "Force at the knee, square to the line of the outer pins.", "N", "F", required=False
            ),
            positive(
                "press_force", "Wanted force of the slider, in place of the knee force.", "N", "Q", required=False
            ),
        ),
        outputs=(
            Output("force_ratio", "Force of the slider over force at the knee, with friction.", "1", "i"),
            Output("ideal_ratio", "The same without friction.", "1", "i_0"),
            Output("efficiency", "Ratio of both.", "1", "η"),
            Output(
                "limit_ratio",
                "Largest force ratio that friction in the pins allows, with straight links.",
                "1",
                "i_max",
            ),
            Output("first_angle", "Angle of the first link from the line of the outer pins.", "deg", "α_1"),
            Output("second_angle", "Angle of the second link.", "deg", "α_2"),
            Output("remaining_travel", "Travel of the slider up to the straight position.", "mm", "s"),
            Output("reached_press_force", "Force of the slider.", "N", "Q_F"),
            Output("required_knee_force", "Knee force for the wanted press force.", "N", "F_req"),
            Output("first_link_force", "Force in the first link.", "N", "S_1"),
            Output("second_link_force", "Force in the second link.", "N", "S_2"),
            Output("side_force", "Force of the slider on its guide.", "N", "F_N"),
        ),
        formulas=(
            "sin α_1 = h/l_1, sin α_2 = h/l_2, i_0 = 1/(tan α_1 + tan α_2)",
            "sin δ_1 = μ·d/l_1, sin δ_2 = μ·d/l_2, β_1 = α_1 + δ_1, β_2 = α_2 + δ_2",
            "i = (1 − μ_G·tan β_2)/(tan β_1 + tan β_2), η = i/i_0, i_max = i at h = 0",
            "s = l_1·(1 − cos α_1) + l_2·(1 − cos α_2)",
            "Q_F = F·i, F_req = Q/i",
            "S_0 = F/(tan β_1 + tan β_2), S_1 = S_0/cos β_1, S_2 = S_0/cos β_2, F_N = S_2·sin β_2",
        ),
        assumptions=(
            "The slider moves along the line of the outer pins.",
            "All pins have the same diameter and friction.",
        ),
        limitations=(
            "Near the straight position the parts stretch and bend. The real force is then set by their stiffness and is lower than "
            "the force ratio says.",
        ),
        sources=(LEVERS,),
        related=("mechanical/M-8110", "mechanical/M-8104"),
        formula=_formula,
    )
)
