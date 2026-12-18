"""mechanical/G-3604 — absolute maximum moment and shear in a simple span under a train of moving wheel loads."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3604"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Absolute maximum moment under a series of moving concentrated loads (structural analysis; influence lines)",
    license_status="public_domain",
    note="For a given set of wheels on a simple span, the moment under a wheel is greatest when the centre of "
    "the span lies midway between that wheel and the resultant of the wheels on the span. The largest reaction "
    "occurs with a wheel at the support. Every wheel and every run of adjacent wheels is tried.",
)


def maximum_moment(loads: list[float], positions: list[float], span: float) -> tuple[float, float, int]:
    """Largest moment, the distance of the critical wheel from the left support, and how many wheels are on the
    span at that instant. positions are measured along the train from its first wheel."""
    best = (0.0, span / 2.0, 0)
    count = len(loads)
    for first in range(count):
        for last in range(first, count):
            total = sum(loads[first : last + 1])
            if total <= 0.0 or positions[last] - positions[first] > span:
                continue
            centroid = sum(p * x for p, x in zip(loads[first : last + 1], positions[first : last + 1], strict=True))
            centroid /= total
            for wheel in range(first, last + 1):
                # Train coordinate that sits at the left support.
                origin = (positions[wheel] + centroid) / 2.0 - span / 2.0
                if positions[first] < origin - 1e-9 or positions[last] > origin + span + 1e-9:
                    continue
                # No other wheel may be on the span in this position.
                if any(
                    origin - 1e-9 <= positions[i] <= origin + span + 1e-9
                    for i in range(count)
                    if not first <= i <= last
                ):
                    continue
                x_wheel = positions[wheel] - origin
                reaction = sum(
                    p * (span - (x - origin)) / span
                    for p, x in zip(loads[first : last + 1], positions[first : last + 1], strict=True)
                )
                moment = reaction * x_wheel - sum(
                    loads[i] * (positions[wheel] - positions[i]) for i in range(first, wheel)
                )
                if moment > best[0]:
                    best = (moment, x_wheel, last - first + 1)
    return best


def maximum_reaction(loads: list[float], positions: list[float], span: float) -> float:
    """Largest end reaction, which is also the largest shear."""
    best = 0.0
    for direction in (1.0, -1.0):
        xs = [direction * x for x in positions]
        origins = [x for x in xs] + [x - span for x in xs]
        for origin in origins:
            reaction = sum(
                p * (span - (x - origin)) / span
                for p, x in zip(loads, xs, strict=True)
                if -1e-9 <= x - origin <= span + 1e-9
            )
            best = max(best, reaction)
    return best


def _formula(v, ctx):
    rows = v["wheels"]
    if not 1 <= len(rows) <= 12:
        raise CalcError(
            "out_of_scope",
            f"{len(rows)} wheel(s) given; this calculation takes 1 to 12.",
            hint="Combine closely spaced wheels of a bogie into one load if there are more.",
        )
    loads = [row["load"] * 1000.0 for row in rows]
    positions, x = [], 0.0
    for i, row in enumerate(rows):
        if i > 0:
            if row["spacing"] <= 0.0:
                raise CalcError(
                    "invalid_value",
                    f"Row {i + 1}: the spacing to the previous wheel must be more than zero.",
                    hint="Only the first row may have a spacing of zero.",
                )
            x += row["spacing"] * 1000.0
        positions.append(x)
    span = v["span"] * 1000.0
    moment, x_wheel, on_span = maximum_moment(loads, positions, span)
    out = {
        "max_moment": moment / 1.0e6,
        "max_shear": maximum_reaction(loads, positions, span) / 1000.0,
        "moment_position": x_wheel / 1000.0,
        "wheels_on_span": float(on_span),
        "total_load": sum(loads) / 1000.0,
    }
    if on_span < len(rows):
        ctx.warn(
            "not_all_wheels_on_span",
            f"The largest moment occurs with {on_span} of the {len(rows)} wheels on the span.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Absolute maximum moment and shear under moving wheel loads",
        version="1.0.0",
        summary=(
            "Largest bending moment and largest shear that a train of wheel loads at fixed spacings can cause "
            "anywhere in a simply supported beam as it crosses, as needed for crane runway girders and for beams "
            "under vehicles. Every wheel and every group of adjacent wheels that fits on the span is tried, so "
            "cases where the heaviest effect occurs with some wheels off the span are found."
        ),
        keywords=(
            "moving loads",
            "absolute maximum moment",
            "crane runway girder",
            "wheel loads",
            "influence line",
            "crane girder",
            "maximum shear",
            "axle loads",
            "移动荷载",
            "绝对最大弯矩",
            "吊车梁",
            "轮压",
            "最不利位置",
        ),
        inputs=(
            Param("span", "Span of the simply supported beam.", unit="m", symbol="L", **_POS),
            Param(
                "wheels",
                "Wheel loads in order along the train.",
                kind="table",
                fields=(
                    Param("load", "Wheel load.", unit="kN", hard_min=0.0),
                    Param(
                        "spacing",
                        "Distance from the previous wheel (zero in the first row).",
                        unit="m",
                        hard_min=0.0,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("max_moment", "Absolute maximum bending moment.", "kN*m", "M_max"),
            Output("max_shear", "Largest shear force, equal to the largest end reaction.", "kN", "V_max"),
            Output(
                "moment_position",
                "Distance from the left support of the wheel under which the largest moment occurs.",
                "m",
                intermediate=True,
            ),
            Output("wheels_on_span", "Number of wheels on the span at that instant.", "1", intermediate=True),
            Output("total_load", "Sum of all wheel loads.", "kN", intermediate=True),
        ),
        formulas=(
            "one wheel: M_max = P·L/4",
            "two equal wheels P at spacing d ≤ 0.586·L: M_max = P·(L − d/2)²/(2·L)",
            "general: critical wheel at L/2 − e/2 from a support",
            "e = distance from that wheel to the resultant of the wheels on the span",
            "largest reaction: a wheel at the support, the others on the span",
        ),
        assumptions=(
            "Static wheel loads at fixed spacings on a simply supported beam; the train can run in either direction.",
        ),
        limitations=(
            "Impact, lateral and longitudinal crane forces and the beam's own weight are not included; add them "
            "separately.",
            "Continuous beams need influence lines and are not covered.",
            "Fatigue is not checked.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3601", "mechanical/G-3606"),
        formula=_formula,
    )
)
