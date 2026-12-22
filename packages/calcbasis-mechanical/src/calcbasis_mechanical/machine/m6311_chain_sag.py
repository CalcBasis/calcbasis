"""mechanical/M-6311 — sag, tension and length of a level hanging chain, belt or rope."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import GRAVITY, exactly_one, positive

CALC_ID = "mechanical/M-6311"

CATENARY = Source(
    title="Catenary with supports at the same height",
    license_status="public_domain",
    note="Uniform flexible chain under its own weight: y = c·cosh(x/c), c = H/(q·g). Solved exactly, not with the "
    "parabola.",
)


def _parameter(calc_target, low: float, high: float) -> float:
    """Root of a function that rises with u = l/(2·c)."""
    for _ in range(300):
        middle = 0.5 * (low + high)
        if middle in (low, high):
            break
        low, high = (middle, high) if calc_target(middle) < 0.0 else (low, middle)
    return 0.5 * (low + high)


def _formula(v, ctx):
    span, weight = v["span_length"] / 1000.0, v["mass_per_length"] * GRAVITY
    given = exactly_one(CALC_ID, v, "sag", "horizontal_tension", "strand_length")
    if given == "horizontal_tension":
        u = weight * span / (2.0 * v["horizontal_tension"])
        if u > 20.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the horizontal tension is far too small for this span.",
                hint="Check the units of tension and mass per length.",
            )
    elif given == "sag":
        ratio = 2.0 * v["sag"] / 1000.0 / span
        # (cosh u − 1)/u, written with sinh so that small sags stay exact
        u = _parameter(lambda x: 2.0 * math.sinh(x / 2.0) ** 2 / x - ratio, 1e-12, 700.0 if ratio > 20.0 else 40.0)
    else:
        ratio = v["strand_length"] / 1000.0 / span
        if ratio <= 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the chain is not longer than the span.",
                hint="Give the length of the hanging strand, a little more than the distance of the supports.",
            )
        u = _parameter(lambda x: math.sinh(x) / x - ratio, 1e-9, 1.0 + 2.0 * math.log(1.0 + 10.0 * ratio))
    scale = span / (2.0 * u)
    level = weight * scale
    sag = 2.0 * scale * math.sinh(u / 2.0) ** 2
    strand = 2.0 * scale * math.sinh(u)
    if sag > 0.1 * span:
        ctx.warn("deep_sag", f"The sag is {100.0 * sag / span:.3g} % of the span, far more than a drive should have.")
    return {
        "sag_result": 1000.0 * sag,
        "horizontal_tension_result": level,
        "end_tension": level + weight * sag,
        "strand_length_result": 1000.0 * strand,
        "excess_length": 1000.0 * (strand - span),
        "sag_ratio": 100.0 * sag / span,
        "end_angle": math.degrees(math.atan(math.sinh(u))),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sag of a chain, belt or rope span (catenary)",
        version="1.0.0",
        summary=(
            "Sag, tension and length of a chain, belt, rope or cable that hangs between two points at the same height: give "
            "one of the three and get the others from the exact catenary."
        ),
        keywords=(
            "chain sag",
            "catenary",
            "slack span",
            "rope sag",
            "cable sag",
            "belt sag",
            "hanging chain tension",
            "链条垂度",
            "悬链线",
            "下垂量",
            "松边垂度",
            "钢丝绳垂度",
            "垂度",
        ),
        inputs=(
            positive("span_length", "Distance of the two points that carry the chain.", "mm", "l"),
            positive("mass_per_length", "Mass per length.", "kg/m", "q"),
            positive("sag", "Sag in the middle. Give this, the tension or the length.", "mm", "f", required=False),
            positive("horizontal_tension", "Horizontal part of the tension.", "N", "H", required=False),
            positive("strand_length", "Length of the hanging strand.", "mm", "s", required=False),
        ),
        outputs=(
            Output("sag_result", "Sag in the middle.", "mm", "f"),
            Output("horizontal_tension_result", "Tension in the middle, equal to its horizontal part.", "N", "H"),
            Output("end_tension", "Tension at the supports.", "N", "T"),
            Output("strand_length_result", "Length of the hanging strand.", "mm", "s"),
            Output("excess_length", "Length of the strand beyond the span.", "mm", "Δs"),
            Output("sag_ratio", "Sag over span.", "percent", "f/l"),
            Output("end_angle", "Slope at the supports.", "deg", "θ"),
        ),
        formulas=(
            "c = H/(q·g), u = l/(2·c)",
            "f = c·(cosh u − 1)",
            "s = 2·c·sinh u",
            "T = H + q·g·f",
            "tan θ = sinh u",
        ),
        assumptions=(
            "Both supports lie at the same height; the chain bends freely and does not stretch.",
            "The mass is spread evenly along the length.",
        ),
        limitations=(
            "Inclined spans of a chain drive are covered approximately in mechanical/M-6307.",
            "Stretch of a rope or belt under tension adds to the length.",
            "Wind, ice and point loads are not included.",
        ),
        sources=(CATENARY,),
        related=("mechanical/M-6303", "mechanical/M-6307"),
        formula=_formula,
    )
)
