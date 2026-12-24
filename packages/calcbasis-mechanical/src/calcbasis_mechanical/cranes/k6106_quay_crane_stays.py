"""mechanical/K-6106 — stays of a quay crane boom."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6106"


def _formula(v, ctx):
    length, hold, place = v["boom_length"], v["stay_place"], v["trolley_place"]
    if hold > length or place > length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stay or the trolley is beyond the end of the boom.",
            hint="Measure both from the boom hinge.",
        )
    line = v["line_mass"] * GRAVITY
    load = v["load_factor"] * v["load_mass"] * GRAVITY
    slope = math.atan2(v["apex_height"], hold + v["apex_behind"])
    back = math.radians(v["back_angle"])
    up = (load * place + line * length**2 / 2.0) / hold
    stay = up / math.sin(slope)
    press = stay * math.cos(slope)
    rear = press / math.cos(back)
    hinge = load + line * length - up
    over = length - hold
    support = -line * over**2 / 2.0 - load * max(0.0, place - hold)

    def moment(x):
        return hinge * x - line * x**2 / 2.0 - load * max(0.0, x - place)

    spots = [min(place, hold)]
    if line > 0.0:
        spots += [hinge / line, (hinge - load) / line]
    field = max([0.0] + [moment(x) for x in spots if 0.0 < x < hold])
    result = {
        "stay_angle": math.degrees(slope),
        "stay_force": stay,
        "boom_compression": press,
        "hinge_force": hinge,
        "field_moment": field,
        "support_moment": support,
        "back_force": rear,
        "apex_force": up + rear * math.sin(back) + v["apex_mass"] * GRAVITY,
    }
    if v["stay_area"] is not None:
        result["stay_stress"] = stay * 10.0 / v["stay_area"]
        if v["elastic_modulus"] is not None:
            reach = (hold + v["apex_behind"]) / math.cos(slope)
            result["stay_stretch"] = result["stay_stress"] / v["elastic_modulus"] * reach
    if v["section_modulus"] is not None and v["boom_area"] is not None:
        result["boom_stress"] = max(field, -support) * 1000.0 / v["section_modulus"] + press * 10.0 / v["boom_area"]
    if hinge < 0.0:
        ctx.warn("hinge_pulls_down", "The load is so far out that the hinge has to hold the boom down.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Quay crane boom: forestay, backstay and apex loads",
        version="1.0.0",
        summary="Pull in the forestay and backstay of a quay crane for any trolley place, with the compression and moments of the boom, the hinge force and the load on the apex frame.",
        keywords=(
            "quay crane forestay backstay force",
            "ship to shore crane boom stay",
            "container crane apex frame load",
            "岸桥 前拉杆 后拉杆 内力",
            "岸边集装箱起重机 前大梁 拉杆",
            "岸桥 梯形架 受力",
        ),
        inputs=(
            positive("boom_length", "Length of the boom from its hinge.", "m", "L"),
            positive("stay_place", "Forestay on the boom, from the hinge.", "m", "x_s"),
            positive("apex_height", "Apex above the boom axis.", "m", "h"),
            optional_zero("apex_behind", "Apex behind the hinge, to the land side.", "m", "x_a", "above the hinge"),
            Param(
                "back_angle",
                "Angle of the backstay below the level line.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=85.0,
            ),
            positive("line_mass", "Mass of the boom per metre, with rails and walkway.", "t/m", "w"),
            positive("load_mass", "Mass of load, spreader and trolley.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param("trolley_place", "Trolley from the hinge.", unit="m", symbol="x_Q", hard_min=0.0),
            optional_zero("apex_mass", "Mass that counts at the apex.", "t", "m_a", "left out"),
            positive("stay_area", "Area of all forestays.", "cm**2", "A_s", required=False),
            positive("elastic_modulus", "Elastic modulus of the stay.", "GPa", "E", required=False),
            positive("section_modulus", "Section modulus of the boom, all girders.", "cm**3", "W", required=False),
            positive("boom_area", "Area of the boom, all girders.", "cm**2", "A_b", required=False),
        ),
        outputs=(
            Output("stay_angle", "Angle of the forestay to the boom.", "deg", "β"),
            Output("stay_force", "Pull of the forestay.", "kN", "S"),
            Output("back_force", "Pull of the backstay.", "kN", "T"),
            Output("boom_compression", "Compression in the boom between hinge and stay.", "kN", "N"),
            Output("hinge_force", "Upright force of the hinge on the boom.", "kN", "V_0"),
            Output("field_moment", "Largest moment between hinge and stay.", "kN*m", "M_1"),
            Output("support_moment", "Moment above the stay.", "kN*m", "M_2"),
            Output("apex_force", "Force down on the apex frame.", "kN", "V_a"),
            Output("stay_stress", "Stress in the forestay.", "MPa", "σ_s"),
            Output("stay_stretch", "Stretch of the forestay.", "mm", "ΔL"),
            Output("boom_stress", "Largest stress in the boom.", "MPa", "σ_b"),
        ),
        formulas=(
            "F = φ·m_Q·g, G = w·g·L, tan β = h/(x_s + x_a)",
            "S = (F·x_Q + G·L/2)/(x_s·sin β), N = S·cos β, T = N/cos α",
            "V_0 = F + G − S·sin β, V_a = S·sin β + T·sin α + m_a·g",
            "M(x) = V_0·x − w·g·x²/2 − F·max(x − x_Q, 0), M_1 = max M(x) from 0 to x_s",
            "M_2 = −w·g·(L − x_s)²/2 − F·max(x_Q − x_s, 0)",
            "σ_s = S/A_s, ΔL = σ_s·(x_s + x_a)/(E·cos β), σ_b = max(M_1, −M_2)/W + N/A_b",
        ),
        assumptions=(
            "The boom turns freely in its hinge and hangs on one forestay, or on several that end at one place.",
            "The backstay takes all of the level pull at the apex. The frame below the apex only carries force down.",
        ),
        limitations=(
            "With a second forestay the forces depend on stiffness. See the page for a jib on two ties.",
            "The trolley load counts as one force. Real wheel loads give a little less moment.",
            "Wind, braking of the trolley and earthquakes add forces.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6109", "mechanical/K-5101", "mechanical/K-5102", "mechanical/K-5109"),
        formula=_formula,
    )
)
