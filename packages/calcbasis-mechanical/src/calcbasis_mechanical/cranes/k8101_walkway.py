"""mechanical/K-8101 — walkways and hand rails on cranes."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, INDIAN, is807, optional_zero, positive

CALC_ID = "mechanical/K-8101"
LOAD = {"maintenance": 300.0, "access": 150.0}
HAND = 30.0  # kg, clause 8.1 c


def _formula(v, ctx):
    span = v["span"]
    point = (v["point_mass"] if v["point_mass"] is not None else LOAD[v["use"]]) * GRAVITY / 1000.0
    line = v["line_load"]
    moment = point * span / 4.0 + line * span**2 / 8.0
    stiff = v["elastic_modulus"] * v["inertia"] * 1e-2
    sag = (point * span**3 / 48.0 + 5.0 * line * span**4 / 384.0) / stiff * 1000.0
    hand = (v["hand_mass"] if v["hand_mass"] is not None else HAND) * GRAVITY / 1000.0
    stress = moment * 1000.0 / v["modulus"]
    result = {
        "point_load": point,
        "moment": moment,
        "stress": stress,
        "shear": point + line * span / 2.0,
        "deflection": sag,
        "span_ratio": span * 1000.0 / sag,
        "hand_force": hand,
    }
    worst = stress
    rail = (v["rail_height"], v["post_spacing"], v["post_modulus"], v["rail_modulus"])
    if any(x is not None for x in rail):
        if any(x is None for x in rail):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the hand rail needs four values.",
                hint="Enter rail_height, post_spacing, post_modulus and rail_modulus, or none of them.",
            )
        height, gap, post, bar = rail
        result["post_moment"] = hand * height
        result["post_stress"] = hand * height * 1000.0 / post
        result["rail_moment"] = hand * gap / 4.0
        result["rail_stress"] = hand * gap / 4.0 * 1000.0 / bar
        worst = max(worst, result["post_stress"], result["rail_stress"])
    if v["allowable_stress"] is not None:
        result["utilization"] = 100.0 * worst / v["allowable_stress"]
        if worst > v["allowable_stress"] * (1.0 + 1e-9):
            ctx.warn("stress_too_high", "The largest stress is above the allowable stress.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crane walkway and hand rail (IS 807)",
        version="1.0.0",
        summary="Moment, stress and deflection of a walkway beam on a crane under the moving load of IS 807, and the bending of hand rail and posts under the side load.",
        keywords=(
            "crane walkway load",
            "crane platform design load",
            "hand rail force crane",
            "service platform crane",
            "起重机 走台 载荷",
            "栏杆 水平力 起重机",
            "起重机 检修平台 强度",
        ),
        inputs=(
            Param(
                "use",
                "Use of the walkway: maintenance, where materials may lie, or access for people only.",
                kind="choice",
                choices=("maintenance", "access"),
            ),
            positive("span", "Span of the beam or plank between its supports.", "m", "l"),
            optional_zero("line_load", "Own weight and other even load on this beam.", "kN/m", "q", "left out"),
            positive("modulus", "Section modulus of the beam.", "cm**3", "W"),
            positive("inertia", "Second moment of area of the beam.", "cm**4", "I"),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E"),
            positive("point_mass", "Another moving load, when your code asks for it.", "kg", "m_P", required=False),
            positive(
                "rail_height", "Height of the hand rail above the fixing of the post.", "m", "h_p", required=False
            ),
            positive("post_spacing", "Distance between the posts.", "m", "s_p", required=False),
            positive("post_modulus", "Section modulus of a post.", "cm**3", "W_p", required=False),
            positive("rail_modulus", "Section modulus of the hand rail.", "cm**3", "W_r", required=False),
            positive(
                "hand_mass",
                "Another side load on the hand rail, when your code asks for it.",
                "kg",
                "m_H",
                required=False,
            ),
            positive("allowable_stress", "Allowable bending stress.", "MPa", "σ_a", required=False),
        ),
        outputs=(
            Output("point_load", "Moving load.", "kN", "P"),
            Output("moment", "Largest moment of the beam.", "kN*m", "M"),
            Output("stress", "Bending stress of the beam.", "MPa", "σ"),
            Output("shear", "Largest shear force, with the load at a support.", "kN", "V"),
            Output("deflection", "Deflection at mid-span.", "mm", "f"),
            Output("span_ratio", "Span over deflection.", "1", "k_f"),
            Output("hand_force", "Side force on the hand rail.", "kN", "F_H"),
            Output("post_moment", "Moment at the foot of a post.", "kN*m", "M_p"),
            Output("post_stress", "Bending stress of a post.", "MPa", "σ_p"),
            Output("rail_moment", "Moment of the hand rail between two posts.", "kN*m", "M_r"),
            Output("rail_stress", "Bending stress of the hand rail.", "MPa", "σ_r"),
            Output("utilization", "Largest stress over the allowable stress.", "percent", "U"),
        ),
        formulas=(
            "P = 300 kg·g for maintenance, 150 kg·g for access, F_H = 30 kg·g",
            "M = P·l/4 + q·l²/8, σ = M/W, V = P + q·l/2",
            "f = P·l³/(48·E·I) + 5·q·l⁴/(384·E·I)",
            "M_p = F_H·h_p, σ_p = M_p/W_p",
            "M_r = F_H·s_p/4, σ_r = M_r/W_r",
        ),
        assumptions=(
            "The beam rests on two supports, and the load stands at the worst place.",
            "One post takes the whole side load, and the hand rail rests freely on the posts.",
        ),
        limitations=(
            INDIAN,
            "The standard does not use these loads for the main girders.",
            "Work safety rules often ask for more, for example 1 kN on the hand rail. Enter those loads instead.",
        ),
        sources=(
            is807(
                "Clause 8.1",
                "Loads on walkways, platforms and hand rails. The bending of beam, rail and posts follows from statics.",
            ),
        ),
        related=("mechanical/K-3004", "mechanical/K-2002"),
        formula=_formula,
    )
)
