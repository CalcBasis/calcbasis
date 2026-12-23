"""mechanical/K-3405 — gantry girder with overhangs and a moving trolley."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3405"


def _formula(v, ctx):
    span, left, right = v["span"], v["left_overhang"], v["right_overhang"]
    first, second, spacing = v["first_wheel"], v["second_wheel"], v["wheel_spacing"]
    weight, gap = v["girder_weight"], v["end_gap"]
    if spacing >= span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the trolley is longer than the span.",
            hint="Check wheel_spacing and span.",
        )

    def dead(x: float) -> float:
        ends = left**2 * (1.0 - x / span) + right**2 * x / span
        return weight * (x * (span - x) - ends) / 2.0

    def with_trolley(x: float, here: float, other: float, side: int) -> float:
        # The wheel "here" stands at x, the other one at x + side·spacing.
        return (
            x * (span - x) / span * here
            + dead(x)
            + other * (x * (span - x - spacing) / span if side > 0 else (x - spacing) * (span - x) / span)
        )

    best, where = max((dead(x), x) for x in (0.0, span))
    for here, other, side in ((first, second, 1), (second, first, -1)):
        low, high = (0.0, span - spacing) if side > 0 else (spacing, span)
        # The moment is a quadratic of x: read its peak from three points.
        middle, half = (low + high) / 2.0, (high - low) / 2.0
        y0, y1, y2 = (with_trolley(x, here, other, side) for x in (low, middle, high))
        curve = y0 - 2.0 * y1 + y2
        x = min(max(middle - half * (y2 - y0) / (2.0 * curve), low), high)
        value = with_trolley(x, here, other, side)
        if value > best:
            best, where = value, x

    def end(length: float, outer: float, inner: float) -> tuple[float, float]:
        """Moment at the leg and load moment about the leg, trolley at the end of this side."""
        reach = max(length - gap, 0.0)
        load = outer * reach + inner * max(reach - spacing, 0.0)
        return load + weight * length**2 / 2.0, outer * reach + inner * (reach - spacing)

    left_moment, left_turn = end(left, first, second)
    right_moment, right_turn = end(right, second, first)
    total, own = first + second, weight * (span + left + right)
    own_right = own * (span + right - left) / (2.0 * span)
    own_left = own - own_right
    largest = total + max(own_left + left_turn / span, own_right + right_turn / span)
    smallest = min(own_left - right_turn / span, own_right - left_turn / span)
    if smallest < -1e-9 * (own + total):
        ctx.warn("leg_lifts", "One leg would lift with the trolley at the other end. Add the leg weight or ballast.")
    return {
        "span_moment": best,
        "position": where,
        "left_leg_moment": left_moment,
        "right_leg_moment": right_moment,
        "largest_moment": max(best, left_moment, right_moment),
        "largest_reaction": largest,
        "smallest_reaction": smallest,
        "own_left": own_left,
        "own_right": own_right,
        "dead_middle": dead(span / 2.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gantry crane girder with overhangs: moving trolley",
        version="1.0.0",
        summary="Largest moment between the legs and at the legs of a gantry crane girder with overhangs, and the largest and smallest leg reactions, for a trolley with two axles that runs from end to end.",
        keywords=(
            "gantry crane overhang girder moment",
            "cantilever gantry crane",
            "moving trolley maximum moment",
            "two wheel moving load girder",
            "gantry crane leg reaction overhang",
            "门式起重机 悬臂 主梁弯矩",
            "龙门吊 悬臂端",
            "小车移动 最大弯矩",
        ),
        inputs=(
            positive("span", "Distance between the legs.", "m", "l"),
            optional_zero("left_overhang", "Length of the girder outside of the left leg.", "m", "c_1", "no overhang"),
            optional_zero(
                "right_overhang", "Length of the girder outside of the right leg.", "m", "c_2", "no overhang"
            ),
            positive(
                "first_wheel", "Load of the left axle of the trolley on this girder, with dynamic factor.", "kN", "P_1"
            ),
            optional_zero("second_wheel", "Load of the right axle on this girder.", "kN", "P_2", "one axle"),
            optional_zero("wheel_spacing", "Distance between the axles.", "m", "s", "one point"),
            optional_zero("girder_weight", "Weight of the girder for each metre.", "kN/m", "q", "not counted"),
            optional_zero(
                "end_gap",
                "Smallest distance between the outer axle and the end of the girder.",
                "m",
                "e",
                "axle at the very end",
            ),
        ),
        outputs=(
            Output("span_moment", "Largest sagging moment between the legs.", "kN*m", "M_f"),
            Output("position", "Place of this moment, from the left leg. A wheel stands there.", "m", "x_m"),
            Output("left_leg_moment", "Hogging moment at the left leg, trolley at the left end.", "kN*m", "M_1"),
            Output("right_leg_moment", "Hogging moment at the right leg, trolley at the right end.", "kN*m", "M_2"),
            Output("largest_moment", "Largest of the three.", "kN*m", "M_max"),
            Output("largest_reaction", "Largest load on a leg.", "kN", "R_max"),
            Output("smallest_reaction", "Smallest load on a leg. Negative: it lifts.", "kN", "R_min"),
            Output("own_left", "Load of the left leg from the girder weight.", "kN", "G_1"),
            Output("own_right", "Load of the right leg from the girder weight.", "kN", "G_2"),
            Output("dead_middle", "Moment from the girder weight in the middle of the span.", "kN*m", "M_q"),
        ),
        formulas=(
            "M_q(x) = q·(x·(l − x) − c_1²·(1 − x/l) − c_2²·x/l)/2",
            "Left axle at x: M(x) = P_1·x·(l − x)/l + P_2·x·(l − x − s)/l + M_q(x)",
            "Right axle at x: M(x) = P_2·x·(l − x)/l + P_1·(x − s)·(l − x)/l + M_q(x)",
            "M_f = max M(x), at x_m",
            "r = max(c_1 − e, 0), M_1 = P_1·r + P_2·max(r − s, 0) + q·c_1²/2, M_2 alike from the other end",
            "G_2 = q·(l + c_1 + c_2)·(l + c_2 − c_1)/(2·l), G_1 = q·(l + c_1 + c_2) − G_2",
            "T_1 = P_1·r + P_2·(r − s), T_2 alike from the other end",
            "R_max = P_1 + P_2 + max(G_1 + T_1/l, G_2 + T_2/l)",
            "R_min = min(G_1 − T_2/l, G_2 − T_1/l)",
        ),
        assumptions=(
            "The girder rests freely on the legs. The trolley keeps its direction: the left axle always stays left.",
            "Both axles stay between the legs for the largest moment in the span.",
        ),
        limitations=(
            "Stiff legs take part of the moment. Use the page on gantry frames for them.",
            "The weight of legs, cab and equipment is not included.",
            "Moments only. Shear, torsion, wind and forces along the girder are separate.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-3402", "mechanical/K-3007", "mechanical/K-3305", "mechanical/K-7002"),
        formula=_formula,
    )
)
