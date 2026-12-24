"""mechanical/R-1410 — Effective width of a beam flange by code."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    SCOPE_CODES,
    aci318,
    en1992,
    is456,
)

CALC_ID = "mechanical/R-1410"


def _formula(v, ctx):
    code, zone, isolated = v["code"], v["zone"], v["isolated"] == "yes"
    span, web, thick = v["span"] * 1e3, v["web_width"], v["flange_thickness"]
    sides = (v["left_gap"], v["right_gap"])
    if max(sides) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the beam has no slab on either side.",
            hint="Give left_gap, right_gap or both.",
        )
    edge = min(sides) <= 0.0
    # half of the clear distance to the next web, or the whole flange that sticks out
    room = tuple(gap if isolated else gap / 2.0 for gap in sides)
    if zone in ("support", "cantilever") and code != "en1992":
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: only EN 1992 gives a width for this zone.",
            hint="Choose simple_span, end_span or inner_span.",
        )
    if zone in ("support", "cantilever") and v["next_span"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: this zone needs next_span.",
            hint="It is the span on the other side of the support.",
        )
    result = {}
    if code == "en1992":
        if zone == "simple_span":
            zero_length = span
        elif zone == "end_span":
            zero_length = 0.85 * span
        elif zone == "inner_span":
            zero_length = 0.7 * span
        elif zone == "support":
            other = v["next_span"] * 1e3
            zero_length = 0.15 * (span + other)
            if not 2.0 / 3.0 * (1 - 1e-9) <= span / other <= 1.5 * (1 + 1e-9):
                ctx.warn(
                    "uneven_spans",
                    "The spans differ by more than 1.5 times. Find the points of zero moment from the analysis.",
                )
        else:
            zero_length = 0.15 * v["next_span"] * 1e3 + span
            if span >= 0.5 * v["next_span"] * 1e3:
                ctx.warn(
                    "long_cantilever",
                    "The cantilever is not below half of the next span. Find the points of zero moment from the analysis.",
                )
        parts = [min(0.2 * b + 0.1 * zero_length, 0.2 * zero_length, b) for b in room]
        result["zero_length"] = zero_length / 1e3
    elif code == "is456":
        zero_length = span if zone == "simple_span" else 0.7 * span
        result["zero_length"] = zero_length / 1e3
        if isolated:
            actual = web + sum(room)
            whole = (0.5 if edge else 1.0) * zero_length / (zero_length / actual + 4.0)
        elif edge:
            whole = zero_length / 12.0 + 3.0 * thick
        else:
            whole = zero_length / 6.0 + 6.0 * thick
        whole = min(whole, sum(room))
        parts = [whole * b / sum(room) for b in room]
    else:
        ctx.warn("old_edition", "ACI 318-95 is an old edition. Use this result for reference only.")
        if isolated:
            if thick < web / 2.0 * (1.0 - 1e-9):
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the flange of an isolated beam must be at least half as thick as the web is wide.",
                    hint="Make the flange thicker (8.10.4).",
                )
            whole = min(3.0 * web, sum(room))
            parts = [whole * b / sum(room) for b in room]
        elif edge:
            parts = [min(span / 12.0, 6.0 * thick, b) for b in room]
        else:
            parts = [min(8.0 * thick, b) for b in room]
            over = (web + sum(parts)) / (span / 4.0)
            if over > 1.0:
                whole = max(span / 4.0 - web, 0.0)
                parts = [whole * part / sum(parts) for part in parts]
    width = web + sum(parts)
    result.update(
        {
            "effective_width": width,
            "left_part": parts[0],
            "right_part": parts[1],
            "available_width": web + sum(room),
            "used_share": 100.0 * width / (web + sum(room)),
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of a beam flange by code",
        version="1.0.0",
        summary="Width of the slab that works with a T-beam or L-beam, to EN 1992-1-1, ACI 318-95 or IS 456.",
        keywords=(
            "effective flange width",
            "T-beam",
            "L-beam",
            "slab as flange",
            "points of zero moment",
            "EN 1992",
            "ACI 318",
            "IS 456",
            "翼缘有效宽度",
            "T形梁翼缘宽度",
            "欧标",
            "印度规范",
        ),
        inputs=(
            Param(
                "code",
                "Design code: EN 1992-1-1, ACI 318-95 (an old edition, for reference only) or IS 456:2000.",
                kind="choice",
                choices=("en1992", "aci318_95", "is456"),
            ),
            Param(
                "zone",
                "Part of the beam: a simple span, the end span or an inner span of a continuous beam, the zone over an inner support, or a cantilever.",
                kind="choice",
                choices=("simple_span", "end_span", "inner_span", "support", "cantilever"),
            ),
            positive("span", "Span of the beam, or the length of the cantilever.", "m", "l"),
            positive(
                "next_span",
                "Span on the other side of the support, for the zones support and cantilever.",
                "m",
                "l_2",
                False,
            ),
            positive("web_width", "Width of the web.", "mm", "b_w"),
            positive("flange_thickness", "Thickness of the slab.", "mm", "h_f"),
            not_negative(
                "left_gap",
                "Clear distance to the next web on the left, 0 without a slab. For an isolated beam, the width that sticks out.",
                "mm",
                "a_1",
            ),
            not_negative(
                "right_gap",
                "Clear distance to the next web on the right, 0 without a slab. For an isolated beam, the width that sticks out.",
                "mm",
                "a_2",
            ),
            Param(
                "isolated",
                "yes for a single T-beam or L-beam that is not part of a floor.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a beam that carries a floor",
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width of the flange, with the web.", "mm", "b_eff"),
            Output("left_part", "Part on the left of the web.", "mm", "b_1"),
            Output("right_part", "Part on the right of the web.", "mm", "b_2"),
            Output("available_width", "Width that belongs to this beam.", "mm", "b"),
            Output("used_share", "Effective width over the available one.", "percent", "p"),
            Output("zero_length", "Distance between the points of zero moment. Not for ACI.", "m", "l_0"),
        ),
        formulas=(
            "b_eff = b_w + b_1 + b_2",
            "EN 1992: b_i = min(0.2·c_i + 0.1·l_0, 0.2·l_0, c_i), c_i = a_i/2",
            "EN 1992: l_0 = l, 0.85·l, 0.7·l, 0.15·(l + l_2), 0.15·l_2 + l for simple span, end span, inner span, support, cantilever",
            "IS 456: b_eff = min(l_0/6 + b_w + 6·h_f, b) with slab on both sides; b_eff = min(l_0/12 + b_w + 3·h_f, b) on one side",
            "IS 456, isolated: b_eff = min[k·l_0/(l_0/b + 4) + b_w, b], k = 1 for a T-beam, 0.5 for an L-beam",
            "IS 456: l_0 = l for a simple span, 0.7·l for continuous beams",
            "ACI 318-95, both sides: b_i = min(8·h_f, c_i), b_eff ≤ l/4",
            "ACI 318-95, one side: b_i = min(l/12, 6·h_f, c_i)",
            "ACI 318-95, isolated: b_eff ≤ 4·b_w",
            "b = b_w + c_1 + c_2, p = b_eff/b",
        ),
        assumptions=(
            "Slab and web are cast together or joined so that they work as one.",
            "For an isolated beam c_i is the whole width that sticks out, not half of the gap.",
        ),
        limitations=(
            SCOPE_CODES,
            "If ACI or IS 456 limits the whole width, it is shared between the sides in proportion to their own widths.",
            "The Hong Kong code is not covered, because its text could not be read.",
            "Over a support the slab is pulled. The width there tells where its bars count, not a pressed flange.",
        ),
        sources=(
            en1992("5.3.2.1", "Effective width of flanges."),
            is456("23.1.2", "Effective width of flange."),
            aci318("8.10", "T-beam construction."),
        ),
        related=(
            "mechanical/R-2501",
            "mechanical/R-2504",
        ),
        formula=_formula,
    )
)
