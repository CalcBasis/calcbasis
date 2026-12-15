"""mechanical/P-704 — load on a pipe support from the adjacent spans and concentrated weights."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p703_span_deflection_slope import WEIGHT_PER_LENGTH

CALC_ID = "mechanical/P-704"

STATICS = Source(
    title="Tributary-span load on a support: half of each adjacent span plus the lever-rule share of "
    "concentrated loads",
    license_status="own_derivation",
    note="Each span is treated as simply supported, so a support takes half the uniform weight of the span on "
    "either side and the share P·(1 − a/L) of a concentrated load at distance a. Continuity shifts load toward "
    "interior supports: under uniform load on equal spans the centre support of a two-span beam takes 1.25·w·L "
    "and the first interior support of a three-span beam 1.10·w·L (standard beam tables). The optional "
    "continuity factor applies such a multiplier to the uniform part.",
)


def _share(load, distance, span, side):
    if load == 0.0:
        return 0.0
    if distance is None:
        raise CalcError(
            "missing_input",
            f"distance_{side} is required when concentrated_load_{side} is given.",
            hint="Give the distance from this support to the valve or other concentrated weight.",
        )
    if span == 0.0 or distance > span:
        raise CalcError(
            "invalid_value",
            f"The concentrated load on the {side} lies outside the {side} span ({distance:g} m > {span:g} m).",
            hint="A load beyond the next support belongs to that support's spans.",
        )
    return load * (1.0 - distance / span)


def _formula(v, ctx):
    left, right = v["span_left"], v["span_right"]
    if left == 0.0 and right == 0.0:
        raise CalcError(
            "invalid_value",
            "Both spans are zero: the support carries no pipe.",
            hint="Give the distance to the next support on at least one side.",
        )
    uniform = v["continuity_factor"] * v["weight_per_length"] * (left + right) / 2.0
    point = _share(v["concentrated_load_left"], v["distance_left"], left, "left") + _share(
        v["concentrated_load_right"], v["distance_right"], right, "right"
    )
    total = uniform + point
    if total > 0.0 and point > uniform:
        ctx.warn(
            "concentrated_load_governs",
            "Concentrated loads make up more than half the support load. Put a support as close to a heavy "
            "valve as practical and check the pipe stress at the valve.",
        )
    return {"support_load": total / 1e3, "uniform_part": uniform / 1e3, "concentrated_part": point / 1e3}


def _span(side: str, symbol: str) -> Param:
    return Param(
        f"span_{side}",
        f"Distance to the next support on the {side}. Use 0 where the pipe ends at this support.",
        unit="m",
        symbol=symbol,
        hard_min=0.0,
    )


def _load(side: str, symbol: str) -> Param:
    return Param(
        f"concentrated_load_{side}",
        f"Weight of a valve, flange pair or other concentrated item in the {side} span.",
        unit="N",
        symbol=symbol,
        default=0.0,
        default_reason="no concentrated weight in this span",
        hard_min=0.0,
    )


def _distance(side: str, symbol: str) -> Param:
    return Param(
        f"distance_{side}",
        f"Distance from this support to the concentrated load in the {side} span.",
        unit="m",
        symbol=symbol,
        required=False,
        hard_min=0.0,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Pipe support load from adjacent spans",
        version="1.0.0",
        summary=(
            "Vertical load on one pipe support: half the uniform weight of the span on each side plus the "
            "lever-rule share of a valve or other concentrated weight in either span, with an optional "
            "continuity factor on the uniform part."
        ),
        keywords=(
            "pipe support load",
            "support reaction pipe",
            "tributary span load",
            "valve weight support load",
            "hanger load calculation",
            "支架载荷",
            "管道支吊架荷载",
            "集中载荷分配",
        ),
        inputs=(
            WEIGHT_PER_LENGTH,
            _span("left", "L_1"),
            _span("right", "L_2"),
            _load("left", "P_1"),
            _distance("left", "a_1"),
            _load("right", "P_2"),
            _distance("right", "a_2"),
            Param(
                "continuity_factor",
                "Multiplier on the uniform part for beam continuity: 1.0 for the tributary-span estimate, 1.25 "
                "for the centre support of two equal spans, 1.10 for the first interior support of three.",
                symbol="k_c",
                default=1.0,
                default_reason="the tributary-span estimate, which is exact for an interior support of a long "
                "run of equal spans",
                hard_min=0.375,
                hard_max=1.25,
            ),
        ),
        outputs=(
            Output("support_load", "Vertical load on the support.", "kN", "R"),
            Output("uniform_part", "Part from the distributed weight.", "kN", "R_w"),
            Output("concentrated_part", "Part from the concentrated loads.", "kN", "R_P"),
        ),
        formulas=(
            "R_w = k_c·w·(L_1 + L_2)/2",
            "R_P = P_1·(1 − a_1/L_1) + P_2·(1 − a_2/L_2)",
            "R = R_w + R_P",
        ),
        assumptions=(
            "The pipe is horizontal and the supports are at the same level and do not settle.",
            "Concentrated loads are shared between the two supports of their span by the lever rule.",
            "Weight only: no thermal, friction, wind, seismic or dynamic loads.",
        ),
        limitations=(
            "Hot piping redistributes weight as it moves; lines that lift off supports or use spring hangers "
            "need a pipe stress analysis.",
            "Risers, elbows in the span and branch connections are not covered: use moments about the supports "
            "for each case.",
            "Add the weight of the support attachment itself, hydrotest water if heavier, and the code's "
            "occasional loads separately.",
        ),
        sources=(STATICS,),
        related=("mechanical/P-105", "mechanical/P-701", "mechanical/P-703"),
        formula=_formula,
    )
)
