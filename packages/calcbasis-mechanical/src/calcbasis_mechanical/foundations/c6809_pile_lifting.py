"""mechanical/C-6809 — Lifting a precast pile: lifting points and moments (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import jgj94, positive, zero
from ._pile_body import ring_area

CALC_ID = "mechanical/C-6809"
_BEST = {
    "one_point": 1.0 - math.sqrt(0.5),
    "two_point": (math.sqrt(2.0) - 1.0) / 2.0,
    "three_point": 1.0 / (2.0 + 2.0 * math.sqrt(6.0)),
}


def _formula(v, ctx):
    length, lift = v["pile_length"], v["lift"]
    size, own = v.get("pile_size"), v.get("weight")
    if (size is None) == (own is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give weight, or pile_size.",
            hint="weight is the weight of the pile per metre. From pile_size it follows by itself.",
        )
    result = {}
    if own is None:
        hole = v["inner_diameter"]
        if v["shape"] == "round":
            area, section = ring_area(size, hole, CALC_ID), math.pi * (size**4 - hole**4) / (32.0 * size)
        elif hole > 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: inner_diameter belongs to round piles.",
                hint="Give weight for a hollow square pile.",
            )
        else:
            area, section = size**2, size**3 / 6.0
        own = v["unit_weight"] * area
    load = v["dynamic_factor"] * own
    best = _BEST[lift] * length
    place = v["lifting_distance"] if v.get("lifting_distance") is not None else best
    if place >= 0.5 * length * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the lifting point lies past the middle of the pile.",
            hint="lifting_distance starts at the end of the pile.",
        )
    over = load * place**2 / 2.0
    if lift == "one_point":
        ground = load * length * (length / 2.0 - place) / (length - place)
        between, rope = ground**2 / (2.0 * load), load * length - ground
        top = over
        result["ground_force"] = ground
    elif lift == "two_point":
        between = load * (length - 2.0 * place) ** 2 / 8.0 - over
        rope, top = load * length / 2.0, over
    else:
        span = (length - 2.0 * place) / 2.0
        middle = load * span**2 / 8.0 - over / 2.0
        shear = load * span / 2.0 + (over - middle) / span
        between = shear**2 / (2.0 * load) - over
        rope, top = load * place + shear, max(over, middle)
        result["middle_force"] = load * length - 2.0 * rope
        result["middle_moment"] = middle
    largest = max(top, between)
    if v.get("pile_size") is not None:
        result["bending_stress"] = largest / section / 1000.0
    if v.get("allowed_moment") is not None:
        result["utilization"] = use = 100.0 * largest / v["allowed_moment"]
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The moment is {use:.4g} % of what the pile may take.")
    return {
        "best_distance": best,
        "largest_moment": largest,
        **result,
        "end_moment": over,
        "span_moment": between,
        "rope_force": rope,
        "distance_used": place,
        "design_weight": load,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Lifting a precast pile: lifting points and moments (JGJ 94)",
        version="1.0.0",
        summary="Best place of one, two or three lifting points on a precast pile, and the moments and rope forces while it is lifted, with the dynamic factor of JGJ 94-2008, 5.8.11.",
        keywords=(
            "pile lifting",
            "pick-up points",
            "precast pile",
            "handling moment",
            "lifting moment",
            "one-point lift",
            "two-point lift",
            "pitching a pile",
            "预制桩吊运",
            "吊点位置",
            "单点吊",
            "双点吊",
            "三点吊",
            "吊装弯矩",
            "起吊",
            "吊运弯矩",
            "动力系数",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "lift",
                "Lift at one point with the other end on the ground, at two points, or at three points.",
                kind="choice",
                choices=("one_point", "two_point", "three_point"),
                default="two_point",
                default_reason="usual for lifting from the stack",
            ),
            positive("pile_length", "Length of the piece of pile.", "m", "L"),
            positive("weight", "Weight of the pile per metre. Give this or pile_size.", "kN/m", "g", False),
            Param(
                "shape",
                "Section of the pile, with pile_size.",
                kind="choice",
                choices=("square", "round"),
                default="square",
                default_reason="most reinforced precast piles are square",
            ),
            positive("pile_size", "Side of the square, or outer diameter.", "m", "d", False),
            zero("inner_diameter", "Inner diameter of a hollow round pile.", "m", "d_1", "a solid pile"),
            positive(
                "unit_weight",
                "Unit weight of the concrete.",
                "kN/m**3",
                "γ_c",
                default=25.0,
                default_reason="reinforced concrete",
            ),
            positive(
                "dynamic_factor",
                "Factor on the weight for shocks.",
                "1",
                "k_d",
                default=1.5,
                default_reason="JGJ 94-2008, 5.8.11",
            ),
            positive(
                "lifting_distance",
                "Distance from the end of the pile to the nearest lifting point. Leave out for the best place.",
                "m",
                "a",
                False,
            ),
            positive(
                "allowed_moment",
                "Moment that the pile may take, for a check. For pipe piles use the cracking moment.",
                "kN*m",
                "M_a",
                False,
            ),
        ),
        outputs=(
            Output("best_distance", "Best distance from the end to the lifting point.", "m", "a_0"),
            Output("largest_moment", "Largest moment while lifting.", "kN*m", "M_max"),
            Output("utilization", "Moment over the allowed moment.", "percent", "η"),
            Output("end_moment", "Moment at the outer lifting point.", "kN*m", "M_1"),
            Output("span_moment", "Largest moment between the supports.", "kN*m", "M_2"),
            Output("middle_moment", "Moment at the middle lifting point.", "kN*m", "M_3"),
            Output("rope_force", "Force in the rope at the outer lifting point.", "kN", "F_1"),
            Output("middle_force", "Force in the rope at the middle lifting point.", "kN", "F_2"),
            Output("ground_force", "Force on the ground at the other end.", "kN", "F_0"),
            Output("bending_stress", "Bending stress in the plain section.", "MPa", "σ"),
            Output("distance_used", "Distance that the moments belong to.", "m", "a_1"),
            Output("design_weight", "Weight per metre with the dynamic factor.", "kN/m", "q"),
        ),
        formulas=(
            "q = k_d·g, g = γ_c·A",
            "one point: a_0 = (1 − √0.5)·L = 0.293·L, F_0 = q·L·(L/2 − a_1)/(L − a_1), M_2 = F_0²/(2·q)",
            "two points: a_0 = 0.207·L, M_2 = q·(L − 2·a_1)²/8 − M_1, F_1 = q·L/2",
            "three points: a_0 = 0.145·L, l = (L − 2·a_1)/2, M_3 = q·l²/8 − M_1/2",
            "three points: V = q·l/2 + (M_1 − M_3)/l, M_2 = V²/(2·q) − M_1, F_1 = q·a_1 + V",
            "three points: F_2 = q·L − 2·F_1",
            "M_1 = q·a_1²/2",
            "M_max = max(M_1, M_2, M_3)",
            "σ = M_max/W",
        ),
        assumptions=(
            "The best place makes the largest moments equal: at the lifting point and in the span, or for three points at all lifting points.",
            "The pile lies level, or for one point has just left the ground. As it turns up the moment gets smaller.",
            "For three points the pile acts as a beam on three supports of the same height.",
        ),
        limitations=(
            SCOPE,
            "The ropes pull straight up. Slanted ropes also press the pile.",
            "A rope over a pulley gives equal forces at three points, and other moments.",
            "JGJ 94 only sets the rule for one and two points; three points follow by statics.",
            "Check the crack width or the stress of the steel for the moment too.",
        ),
        sources=(jgj94("5.8.11", "Equal moments at the lifting point and in the span, and the factor 1.5."),),
        related=(
            "mechanical/C-6806",
            "mechanical/C-6803",
            "mechanical/C-6812",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)
