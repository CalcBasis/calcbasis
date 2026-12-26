"""mechanical/J-3704 — forces in two-hinged and three-hinged parabolic arches."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import missing, wrong

CALC_ID = "mechanical/J-3704"


def _formula(v, ctx):
    span, rise, q, force = v["span"], v["rise"], v["load"], v["point_load"]
    if q == 0.0 and force == 0.0:
        raise missing(CALC_ID, "the arch has no load.", "Give load or point_load.")
    loaded = span if v["loaded_length"] is None else v["loaded_length"]
    place = v["point_position"]
    if force > 0.0 and place is None:
        raise missing(CALC_ID, "point_load needs point_position.", "Give its distance from the left support.")
    place = place or 0.0
    section = v["section"]
    if max(loaded, place, section or 0.0) > span * (1.0 + 1e-9):
        raise wrong(CALC_ID, "a load or the section lies outside of the span.", "Check the distances.")
    right = (q * loaded**2 / 2.0 + force * place) / span
    left = q * loaded + force - right

    def beam(x):
        """Moment of a straight beam with the same span and loads."""
        return (
            left * x - q * min(x, loaded) ** 2 / 2.0 - q * loaded * max(x - loaded, 0.0) - force * max(x - place, 0.0)
        )

    if v["hinges"] == "three":
        thrust = beam(span / 2.0) / rise
    else:
        k, part = place / span, loaded / span
        thrust = 0.625 * force * span / rise * (k - 2.0 * k**3 + k**4)
        thrust += 0.625 * q * span**2 / rise * (part**2 / 2.0 - part**4 / 2.0 + part**5 / 5.0)

    def moment(x):
        return beam(x) - thrust * 4.0 * rise * x * (span - x) / span**2

    # The moment is a parabola between the ends of the loads, so its extremes lie there or where its slope is zero.
    ends = sorted({0.0, min(loaded, span), min(place, span), span})
    points = list(ends)
    for a, b in zip(ends, ends[1:], strict=False):
        if b - a > 1e-9 * span:
            m, half = (a + b) / 2.0, (b - a) / 2.0
            low, mid, high = moment(a), moment(m), moment(b)
            curve = low - 2.0 * mid + high
            if abs(curve) > 1e-12 * (abs(low) + abs(mid) + abs(high)):
                top = m - half * (high - low) / (2.0 * curve)
                if a < top < b:
                    points.append(top)
    size = 1e-9 * (q * span + force) * span
    values = [(0.0 if abs(moment(x)) < size else moment(x), x) for x in points]
    most, least = max(values, key=lambda p: (p[0], -p[1])), min(values, key=lambda p: (p[0], p[1]))
    out = {
        "thrust": thrust,
        "left_reaction": left,
        "right_reaction": right,
        "largest_sagging": most[0],
        "largest_hogging": least[0],
    }
    if most[0] > 0.0:
        out["sagging_position"] = most[1]
    if least[0] < 0.0:
        out["hogging_position"] = least[1]
    if section is not None:
        slope = math.atan(4.0 * rise * (span - 2.0 * section) / span**2)
        cut = left - q * min(section, loaded) - (force if section > place else 0.0)
        out["section_moment"] = moment(section)
        out["section_shear"] = cut * math.cos(slope) - thrust * math.sin(slope)
        out["section_axial"] = thrust * math.cos(slope) + cut * math.sin(slope)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Forces in two-hinged and three-hinged parabolic arches",
        version="1.0.0",
        summary="Reactions, thrust, bending moment, shear and axial force of a parabolic arch under an even load on all or part of the span and a point load.",
        keywords=(
            "three-hinged arch",
            "two-hinged arch",
            "parabolic arch",
            "arch thrust",
            "arch bending moment",
            "三铰拱",
            "两铰拱",
            "抛物线拱",
            "拱推力",
            "拱的内力",
        ),
        inputs=(
            Param(
                "hinges",
                "three: hinges at both supports and at the crown. two: hinges at the supports only.",
                kind="choice",
                choices=("three", "two"),
            ),
            Param("span", "Span between the supports.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("rise", "Rise of the crown.", unit="m", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "load",
                "Even load on the plan.",
                unit="kN/m",
                symbol="q",
                required=False,
                default=0.0,
                default_reason="no even load",
                hard_min=0.0,
            ),
            Param(
                "loaded_length",
                "Length of the even load, from the left support.",
                unit="m",
                symbol="c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "point_load",
                "Point load.",
                unit="kN",
                symbol="P",
                required=False,
                default=0.0,
                default_reason="no point load",
                hard_min=0.0,
            ),
            Param(
                "point_position",
                "Distance of the point load from the left support.",
                unit="m",
                symbol="a_P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "section",
                "Distance of a section from the left support.",
                unit="m",
                symbol="x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("thrust", "Thrust at the supports.", "kN", "H"),
            Output("left_reaction", "Upright reaction at the left.", "kN", "V_A"),
            Output("right_reaction", "Upright reaction at the right.", "kN", "V_B"),
            Output("largest_sagging", "Largest moment with tension inside.", "kN*m", "M_max"),
            Output("largest_hogging", "Largest moment with tension outside, as a negative value.", "kN*m", "M_min"),
            Output("sagging_position", "Where the largest sagging moment is.", "m", "x_1"),
            Output("hogging_position", "Where the largest hogging moment is.", "m", "x_2"),
            Output("section_moment", "Moment at the section.", "kN*m", "M_x"),
            Output("section_shear", "Shear force at the section, across the arch.", "kN", "Q_x"),
            Output("section_axial", "Axial compression at the section.", "kN", "N_x"),
        ),
        formulas=(
            "y = 4·f·x·(L − x)/L², M = M_0 − H·y",
            "H = M_0(L/2)/f with three hinges",
            "H = (5/8)·(P·L/f)·(k − 2·k³ + k⁴), k = a_P/L, with two hinges",
            "H = (5/8)·(q·L²/f)·(κ²/2 − κ⁴/2 + κ⁵/5), κ = c/L, with two hinges",
            "N = H·cos φ + Q_0·sin φ, Q = Q_0·cos φ − H·sin φ",
        ),
        assumptions=(
            "Both supports at the same height, and the axis is a parabola.",
            "Two hinges: the ring stiffens toward the supports as I = I_c/cos φ, and its shortening does not count.",
            "At a point load the section lies just left of it.",
        ),
        limitations=(
            "First-order forces. Check buckling in and out of the plane apart from this.",
            "Temperature, shrinkage and settlement also bend an arch with two hinges.",
            "With two hinges and a low rise (below about L/10) the shortening of the ring lowers the thrust noticeably.",
        ),
        sources=(
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="parabolic arch",
                note="Equilibrium with a hinge at the crown, and zero change of the span with I = I_c/cos φ for two hinges.",
            ),
        ),
        related=(
            "mechanical/J-3701",
            "mechanical/J-3702",
        ),
        formula=_formula,
    )
)
