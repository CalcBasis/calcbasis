"""mechanical/F-5107 — hose length with its change under pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

PM_HOSE = Source(
    title="Sweat the small stuff",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://powermotiontech.com/hydraulics/hose-tubing/article/21883173/sweat-the-small-stuff",
    note="Read for the change in length of hydraulic hoses under pressure, + 2 % to - 4 %, and for the advice to make the "
    "hose a little longer than the distance. ISO 1436 was not read.",
)
HOSE_GEOMETRY = Source(
    title="CalcBasis derivation: length of a flat arc between two fixed ends",
    license_status="own_derivation",
    note="The arc is taken as a circle through both ends and solved without approximation.",
)

CALC_ID = "mechanical/F-5107"


def _arc_rise(length: float, chord: float) -> float:
    """Rise of a circular arc of this length over the chord."""
    if length <= chord:
        return 0.0
    low, high = 0.0, math.pi  # half angle of the arc
    for _ in range(200):
        middle = 0.5 * (low + high)
        if middle == 0.0 or math.sin(middle) / middle > chord / length:
            low = middle
        else:
            high = middle
    half = 0.5 * (low + high)
    return length / (2.0 * half) * (1.0 - math.cos(half))


def _formula(v, ctx):
    distance, shorter, longer = v["distance"], v["shortening"], v["lengthening"]
    least = distance / (1.0 - shorter)
    length = v["hose_length"] if v["hose_length"] is not None else least + v["extra_length"]
    if length < distance * (1.0 - 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the hose is shorter than the distance between the fittings. No result is returned.",
            hint="Give the free length of the hose between the two fittings.",
        )
    short, long = length * (1.0 - shorter), length * (1.0 + longer)
    if short < distance * (1.0 - 1e-9):
        ctx.warn(
            "hose_pulls_on_fittings",
            "Under pressure the hose becomes shorter than the distance and pulls on its fittings: take a longer one.",
        )
    if long >= 1.5 * distance:
        ctx.warn("hose_very_slack", "The hose is much longer than the distance; lay it in a bend and check its radius.")
    return {
        "least_length": least,
        "hose_length_used": length,
        "shortest_length": short,
        "longest_length": long,
        "slack_at_rest": length - distance,
        "rise_at_rest": _arc_rise(length, distance),
        "largest_rise": _arc_rise(long, distance),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic hose length with its change under pressure",
        version="1.0.0",
        summary=(
            "Least length of a hose between two fixed fittings so that it does not pull on them when it gets "
            "shorter under pressure, the lengths it takes on, and how far it bows out at rest and under pressure."
        ),
        keywords=(
            "hose length change under pressure",
            "hose shortens under pressure",
            "hose slack allowance",
            "hydraulic hose assembly length",
            "hose elongation",
            "软管长度变化",
            "软管 受压 缩短",
            "软管 余量",
            "胶管 长度 计算",
            "软管 伸长率",
        ),
        inputs=(
            positive(
                "distance", "Straight distance between the two fittings, where the hose begins and ends.", "mm", "a"
            ),
            positive(
                "hose_length",
                "Free length of the hose without pressure, if you have chosen it.",
                "mm",
                "L",
                required=False,
            ),
            Param(
                "extra_length",
                "Length to add to the least one when no hose length is given.",
                unit="mm",
                symbol="L_x",
                required=False,
                default=0.0,
                default_reason="least length",
                hard_min=0.0,
            ),
            Param(
                "shortening",
                "Largest shortening under pressure, as a share.",
                symbol="ε_1",
                required=False,
                default=0.04,
                default_reason="4 %, Power & Motion",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "lengthening",
                "Largest lengthening under pressure, as a share.",
                symbol="ε_2",
                required=False,
                default=0.02,
                default_reason="2 %, Power & Motion",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("least_length", "Least length of the hose without pressure.", "mm", "L_min"),
            Output("hose_length_used", "Length of the hose used here.", "mm", "L_h"),
            Output("shortest_length", "Length when the hose shortens most.", "mm", "L_1"),
            Output("longest_length", "Length when the hose lengthens most.", "mm", "L_2"),
            Output("slack_at_rest", "Length above the distance without pressure.", "mm", "ΔL"),
            Output("rise_at_rest", "How far the hose bows out without pressure.", "mm", "h_0"),
            Output("largest_rise", "How far the hose bows out at its longest.", "mm", "h_2"),
        ),
        formulas=(
            "L_min = a/(1 − ε_1)",
            "L_1 = (1 − ε_1)·L_h, L_2 = (1 + ε_2)·L_h",
            "ΔL = L_h − a",
            "sin(β)/β = a/L",
            "h = L·(1 − cos β)/(2·β)",
        ),
        assumptions=(("Both ends stand still and point at each other; the hose bows out as a flat arc of a circle."),),
        limitations=(
            ("The pressure can turn the hose as well: never mount it twisted."),
            ("Hoses that move need length for the travel, and the bending radius near the fittings must be kept."),
            (
                "The change in length of a hose type is on its data sheet; hoses with textile braid can differ "
                "from the range used here."
            ),
        ),
        sources=(
            PM_HOSE,
            HOSE_GEOMETRY,
        ),
        related=(
            "mechanical/F-5109",
            "mechanical/F-5112",
            "mechanical/F-5002",
        ),
        formula=_formula,
    )
)
