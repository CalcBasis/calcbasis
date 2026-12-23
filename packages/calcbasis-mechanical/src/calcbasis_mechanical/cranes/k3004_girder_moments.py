"""mechanical/K-3004 — largest moment and shear of a bridge crane girder."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3004"


def _moment(x, span, loads):
    """Moment at x of a simple span under point loads (force, position)."""
    return sum(f * (span - a) * x / span if x <= a else f * a * (span - x) / span for f, a in loads)


def _peak(func, low, high, breaks):
    """Largest value of a function that is a parabola between the breaks."""
    cuts = sorted({low, high, *(b for b in breaks if low < b < high)})
    best = max((func(x), -x) for x in cuts)
    for a, b in zip(cuts, cuts[1:], strict=False):
        mid = (a + b) / 2.0
        ya, ym, yb = func(a), func(mid), func(b)
        bend = ya - 2.0 * ym + yb
        if bend < 0.0:
            t = (ya - yb) / (2.0 * bend)  # vertex in half lengths from the middle
            if -1.0 < t < 1.0:
                x = mid + t * (b - a) / 2.0
                best = max(best, (func(x), -x))
    return best[0], -best[1]


def _formula(v, ctx):
    span, base, gap = v["span"], v["wheel_distance"], v["end_gap"]
    first, second = v["left_wheel"], v["right_wheel"]
    last = span - gap - base
    if last < gap:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the trolley does not fit on the span.",
            hint="Check span, wheel_distance and end_gap.",
        )
    line = v["line_load"]
    points = [(row["force"], row["position"]) for row in v["fixed_loads"] or ()]
    if any(a > span for _, a in points):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: a fixed load lies outside the span.", hint="Measure from the left rail."
        )

    def fixed(x):
        return line * x * (span - x) / 2.0 + _moment(x, span, points)

    def wheels(x, left):
        return _moment(x, span, [(first, left), (second, left + base)])

    stops = [a for _, a in points]

    def largest(own):
        def total(x, left):
            return wheels(x, left) + (fixed(x) if own else 0.0)

        found = [
            _peak(lambda x: total(x, x), gap, last, stops),  # section under the left wheel
            _peak(lambda x: total(x, x - base), gap + base, span - gap, stops),
        ]
        for left in (gap, last):
            found.append(_peak(lambda x, at=left: total(x, at), 0.0, span, [*stops, left, left + base]))
        return max(found, key=lambda pair: pair[0])

    whole, place = largest(True)
    moving, _ = largest(False)
    still_left = line * span / 2.0 + sum(f * (1.0 - a / span) for f, a in points)
    still_right = line * span / 2.0 + sum(f * a / span for f, a in points)
    near = first * (1.0 - gap / span) + second * (1.0 - (gap + base) / span)
    far = first * last / span + second * (last + base) / span
    return {
        "largest_moment": whole,
        "moment_place": place,
        "fixed_moment": fixed(place),
        "trolley_moment": moving,
        "left_reaction": still_left + near,
        "right_reaction": still_right + far,
        "fixed_left": still_left,
        "fixed_right": still_right,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bridge crane girder: largest moment and shear",
        version="1.0.0",
        summary="Largest bending moment and end reactions of a bridge crane girder from its own weight, fixed loads such as cab and drives, and a trolley with two unequal wheels.",
        keywords=(
            "bridge crane girder moment",
            "moving load girder maximum moment",
            "crane girder shear force",
            "two unequal wheel loads",
            "桥式起重机 主梁 弯矩",
            "小车轮压 主梁 最大弯矩 剪力",
            "司机室 集中载荷 主梁",
        ),
        inputs=(
            positive("span", "Span of the girder between the rails.", "m", "S"),
            positive(
                "left_wheel", "Load of the left trolley wheel on this girder, with the dynamic factor.", "kN", "P_1"
            ),
            positive(
                "right_wheel", "Load of the right trolley wheel on this girder, with the dynamic factor.", "kN", "P_2"
            ),
            positive("wheel_distance", "Distance between these two wheels.", "m", "c"),
            optional_zero(
                "end_gap", "Smallest distance of a wheel from the end of the span.", "m", "e", "wheels reach the ends"
            ),
            optional_zero(
                "line_load", "Own weight of girder, rail and walkway, spread evenly.", "kN/m", "q", "no weight"
            ),
            Param(
                "fixed_loads",
                "Loads that stay in place, such as cab, drives and cabinets.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=20,
                fields=(
                    Param("force", "Weight.", unit="kN", symbol="F", hard_min=0.0),
                    Param("position", "Distance from the left rail.", unit="m", symbol="a", hard_min=0.0),
                ),
            ),
        ),
        outputs=(
            Output("largest_moment", "Largest bending moment.", "kN*m", "M"),
            Output("moment_place", "Its place from the left rail.", "m", "x_M"),
            Output("fixed_moment", "Part of it from own weight and fixed loads.", "kN*m", "M_f"),
            Output("trolley_moment", "Largest moment of the trolley alone.", "kN*m", "M_P"),
            Output("left_reaction", "Largest reaction and shear force at the left end.", "kN", "R_L"),
            Output("right_reaction", "Largest reaction and shear force at the right end.", "kN", "R_R"),
            Output("fixed_left", "Left reaction without the trolley.", "kN", "R_Lf"),
            Output("fixed_right", "Right reaction without the trolley.", "kN", "R_Rf"),
        ),
        formulas=(
            "M_f(x) = q·x·(S − x)/2 + Σ F·min(x·(S − a), a·(S − x))/S",
            "M = max over x and trolley position of M_f(x) + M_P(x)",
            "R_L = q·S/2 + Σ F·(1 − a/S) + P_1·(1 − e/S) + P_2·(1 − (e + c)/S)",
            "R_R = q·S/2 + Σ F·a/S + P_1·(1 − (e + c)/S) + P_2·(1 − e/S)",
        ),
        assumptions=(
            "The girder rests on both ends without restraint.",
            "Both wheels always stay on the span, and the left wheel stays left.",
        ),
        limitations=(
            "Vertical loads only. Braking bends the girder sideways as well.",
            "The page gives static forces. Put dynamic factors into the loads.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-3007",
            "mechanical/K-3011",
            "mechanical/K-3405",
            "mechanical/K-2501",
            "mechanical/K-3308",
        ),
        formula=_formula,
    )
)
