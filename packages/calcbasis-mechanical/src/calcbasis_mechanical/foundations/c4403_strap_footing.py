"""mechanical/C-4403 — Strap footing: edge column tied to an inner column."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import positive, statics

CALC_ID = "mechanical/C-4403"
SCOPE = (
    "Statics with a straight line of soil pressure. It is not tied to one code; regional codes may set other limits."
)


def _formula(v, ctx):
    q1, q2, n1, n2 = v["service_load_1"], v["service_load_2"], v["design_load_1"], v["design_load_2"]
    s, a, b = v["spacing"], v["edge_distance"], v["footing_length"]
    off = b / 2.0 - a
    if off <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the middle of footing 1 lies outside column 1 or below it, so no strap is needed.",
            hint="A strap footing serves a column that stands closer to the edge than the middle of its footing.",
        )
    if b - a >= s:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: footing 1 reaches column 2.",
            hint="Use a combined footing (mechanical/C-4401).",
        )
    lever = s - off
    r1, d1 = q1 * s / lever, n1 * s / lever
    shear = d1 - n1
    if q1 + q2 - r1 <= 0.0 or n1 + n2 - d1 <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the strap lifts column 2 off the ground.",
            hint="Shorten footing 1 or use a combined footing.",
        )
    r2, allowed = q1 + q2 - r1, v["net_allowable_pressure"]
    carried = r2 if v["count_uplift"] == "yes" else q2
    zero = n1 * b / d1
    return {
        "reaction_1": r1,
        "reaction_2": r2,
        "eccentricity": off,
        "width_1": r1 / (allowed * b),
        "area_2": carried / allowed,
        "side_2": math.sqrt(carried / allowed),
        "design_pressure_1": d1 / (r1 / allowed),
        "strap_shear": shear,
        "strap_moment": shear * (s - (b - a)),
        "largest_moment": n1 * (zero - a) - d1 / b * zero * zero / 2.0,
        "largest_place": zero,
        "design_reaction_2": n1 + n2 - d1,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Strap footing: edge column tied to an inner column",
        version="1.0.0",
        summary="Reactions and sizes of two footings when a strap beam ties an edge column with an eccentric footing to an inner column, with the shear and the moment of the strap.",
        keywords=(
            "footing cannot cross the property line",
            "边柱基础不能出红线",
            "strap footing",
            "cantilever footing",
            "strap beam",
            "edge column",
            "property line",
            "eccentric footing",
            "悬臂基础",
            "拉梁基础",
            "偏心边柱",
            "连梁基础",
            "边柱偏心基础",
            "地界线",
            "杠杆梁",
        ),
        inputs=(
            positive("service_load_1", "Load of column 1 without load factors.", "kN", "Q_1"),
            positive("design_load_1", "Load of column 1 with load factors.", "kN", "N_1"),
            positive("service_load_2", "Load of column 2 without load factors.", "kN", "Q_2"),
            positive("design_load_2", "Load of column 2 with load factors.", "kN", "N_2"),
            positive("spacing", "Distance between the middles of the two columns.", "m", "s"),
            positive(
                "edge_distance", "From the middle of the edge column 1 to the outer edge of its footing.", "m", "a"
            ),
            positive("footing_length", "Length of footing 1 along the strap.", "m", "b_1"),
            positive(
                "net_allowable_pressure",
                "Allowed soil pressure less the weight of the footing and of the soil on it.",
                "kPa",
                "q_a",
            ),
            Param(
                "count_uplift",
                "Whether footing 2 may be smaller because the strap pulls column 2 up.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the strap pulls less when column 1 is not fully loaded, so footing 2 is sized for the whole column load",
            ),
        ),
        outputs=(
            Output("reaction_1", "Ground reaction of footing 1 without load factors.", "kN", "R_1"),
            Output("reaction_2", "Ground reaction of footing 2 without load factors.", "kN", "R_2"),
            Output("eccentricity", "From column 1 to the middle of its footing.", "m", "e"),
            Output("width_1", "Width of footing 1 across the strap.", "m", "l_1"),
            Output("area_2", "Area of footing 2.", "m**2", "A_2"),
            Output("side_2", "Side of a square footing 2.", "m", "b_2"),
            Output("design_pressure_1", "Soil pressure of footing 1 with load factors.", "kPa", "q_u1"),
            Output("strap_shear", "Shear of the strap between the footings, with load factors.", "kN", "V"),
            Output(
                "strap_moment", "Moment of the strap at the inner edge of footing 1, tension at the top.", "kN*m", "M_s"
            ),
            Output("largest_moment", "Largest moment, inside footing 1, tension at the top.", "kN*m", "M_max"),
            Output("largest_place", "Its distance from the outer edge.", "m", "x_0"),
            Output("design_reaction_2", "Ground reaction of footing 2 with load factors.", "kN", "R_2d"),
        ),
        formulas=(
            "e = b_1/2 − a",
            "R_1 = Q_1·s/(s − e), R_2 = Q_1 + Q_2 − R_1",
            "l_1 = R_1/(q_a·b_1), A_2 = Q_2/q_a, b_2 = √A_2",
            "V = N_1·e/(s − e), M_s = V·(s − b_1 + a)",
            "x_0 = N_1·b_1/R_1d, R_1d = N_1·s/(s − e)",
            "M_max = N_1·(x_0 − a) − R_1d·x_0²/(2·b_1)",
        ),
        assumptions=(
            "The strap is stiff, weightless and does not rest on the ground.",
            "The soil pressure below each footing is even.",
            "The columns bring no moments; the loads act as points.",
        ),
        limitations=(
            SCOPE,
            "The strap needs enough stiffness to keep footing 1 level. Make it at least as stiff as the footings and keep it clear of the soil.",
            "The bars and the shear strength follow by the code you use.",
            "Check punching and bending of both footings on their own (mechanical/C-4101 to C-4104).",
        ),
        sources=(statics,),
        related=(
            "mechanical/C-4401",
            "mechanical/C-4402",
            "mechanical/C-4409",
            "mechanical/C-3301",
        ),
        formula=_formula,
    )
)
