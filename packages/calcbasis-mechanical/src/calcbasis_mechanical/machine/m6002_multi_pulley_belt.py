"""mechanical/M-6002 — length and arcs of contact of a belt around several pulleys."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-6002"

LOOP = Source(
    title="Geometry of a closed belt around any number of pulleys",
    license_status="own_derivation",
    note="Each span is the common tangent of two circles: outer tangent when both pulleys lie on the same side of the "
    "belt, inner tangent when they lie on opposite sides. The arcs follow from the change of direction. A closed loop "
    "turns by 360° in all, which is used to check the order of the pulleys.",
)


def _loop(points: list[tuple[float, float]], radii: list[float]) -> tuple[list[float], list[float]] | None:
    """Spans and arcs of contact for a loop that runs counterclockwise, or None if there is no such loop."""
    count = len(points)
    spans, headings = [], []
    for i in range(count):
        (x1, y1), (x2, y2) = points[i], points[(i + 1) % count]
        gap, distance = radii[(i + 1) % count] - radii[i], math.hypot(x2 - x1, y2 - y1)
        spans.append(math.sqrt(distance**2 - gap**2))
        headings.append(math.atan2(y2 - y1, x2 - x1) - math.asin(gap / distance))
    arcs = []
    for i, radius in enumerate(radii):
        turn = (headings[i] - headings[i - 1]) * (1.0 if radius > 0.0 else -1.0)
        arcs.append(turn % (2.0 * math.pi))
    total = sum(arc if radius > 0.0 else -arc for arc, radius in zip(arcs, radii, strict=True))
    return (spans, arcs) if abs(total - 2.0 * math.pi) < 1e-9 else None


def _formula(v, ctx):
    rows = v["pulleys"]
    if any(row["outside"] not in (0.0, 1.0) for row in rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column outside takes only 0 or 1.",
            hint="Give 0 for a pulley inside the belt loop and 1 for one on the back of the belt.",
        )
    points = [(row["x"], row["y"]) for row in rows]
    radii = [row["diameter"] / 2.0 * (-1.0 if row["outside"] else 1.0) for row in rows]
    for i, (x1, y1) in enumerate(points):
        for j in range(i):
            if math.hypot(x1 - points[j][0], y1 - points[j][1]) <= abs(radii[i]) + abs(radii[j]):
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: pulleys {j + 1} and {i + 1} touch or overlap.",
                    hint="Check the positions and diameters of these two rows.",
                )
    # the list may run either way round: a mirrored drive has the same lengths and arcs
    found = _loop(points, radii) or _loop([(x, -y) for x, y in points], radii)
    if found is None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the belt cannot run around the pulleys in this order.",
            hint="List the pulleys in the order the belt meets them, and check which side of the belt each one touches: "
            "inside the loop or outside (back of the belt). A pulley the belt would miss has to be left out.",
        )
    spans, arcs = found
    smallest = min(range(len(arcs)), key=arcs.__getitem__)
    return {
        "belt_length": sum(spans) + sum(arc * abs(radius) for arc, radius in zip(arcs, radii, strict=True)),
        "smallest_wrap": math.degrees(arcs[smallest]),
        "smallest_wrap_pulley": float(smallest + 1),
        "first_wrap": math.degrees(arcs[0]),
        "longest_span": max(spans),
        "longest_span_after_pulley": float(spans.index(max(spans)) + 1),
        "shortest_span": min(spans),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Belt around several pulleys: length and arcs of contact",
        version="1.0.0",
        summary=(
            "Length of a belt that runs around any number of pulleys and idlers, inside or outside the loop, with the "
            "smallest arc of contact and the longest and shortest free span."
        ),
        keywords=(
            "serpentine belt",
            "multi-pulley belt drive",
            "idler pulley",
            "belt tensioner",
            "belt length",
            "arc of contact",
            "wrap angle",
            "多轮带传动",
            "惰轮",
            "张紧轮",
            "蛇形带",
            "包角",
            "带长",
        ),
        inputs=(
            Param(
                "pulleys",
                "Pulleys in the order the belt meets them, one row each, either way round.",
                kind="table",
                fields=(
                    Param("x", "Horizontal position of the centre.", unit="mm", symbol="x_i"),
                    Param("y", "Vertical position of the centre.", unit="mm", symbol="y_i"),
                    positive("diameter", "Diameter at the belt line.", "mm", "d_i"),
                    Param(
                        "outside",
                        "0: the pulley lies inside the belt loop. 1: it presses on the back of the belt from outside.",
                        symbol="o_i",
                        default=0.0,
                        default_reason="driving and driven pulleys lie inside the loop",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                ),
                min_rows=2,
            ),
        ),
        outputs=(
            Output("belt_length", "Length of the belt line.", "mm", "L"),
            Output("smallest_wrap", "Smallest arc of contact.", "deg", "β_min"),
            Output("smallest_wrap_pulley", "Row of the pulley with the smallest arc.", "1"),
            Output("first_wrap", "Arc of contact on the first pulley of the list.", "deg", "β_1"),
            Output("longest_span", "Longest free span.", "mm", "l_max"),
            Output("longest_span_after_pulley", "Row of the pulley before the longest span.", "1"),
            Output("shortest_span", "Shortest free span.", "mm", "l_min"),
        ),
        formulas=(
            "l_i = √[a_i² − (r_(i+1) − r_i)²], r < 0 outside the loop",
            "θ_i = θ_a,i − arcsin[(r_(i+1) − r_i)/a_i]",
            "β_i = |θ_i − θ_(i−1)|",
            "L = Σ l_i + Σ β_i·|r_i|",
        ),
        assumptions=(
            "All pulleys lie in one plane, and the spans are straight.",
            "Every pulley is given with the diameter of the belt line; on the back of a V-belt this is the pulley "
            "diameter plus twice the distance from the belt line to the back.",
        ),
        limitations=(
            "Only pulleys are checked for contact with each other; a span may still pass through another pulley or part.",
            "Loops in which the belt crosses itself are not covered.",
            "Tensions and movement of a spring tensioner are not calculated.",
        ),
        sources=(LOOP,),
        related=("mechanical/M-6001", "mechanical/M-6003", "mechanical/M-6005"),
        formula=_formula,
    )
)
