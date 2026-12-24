"""Small rules that the raft and basement calculations share: critical sections, flat-slab moments and bars."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

from ._concrete import CONCRETE, STEEL, limit_depth, side_ratio, stress_block

GRADE = Param("concrete", "Strength grade of the concrete.", kind="choice", choices=tuple(CONCRETE))
BARS = Param("steel", "Steel grade of the bars.", kind="choice", choices=tuple(STEEL))
# share of the static moment in an end span: at the first inner support, in the span, at the edge (ACI 318-95, 13.6.3.3)
END_SPAN = {
    "simply_supported": (0.75, 0.63, 0.0),
    "slab_edge": (0.70, 0.52, 0.26),
    "edge_beam": (0.70, 0.50, 0.30),
    "clamped": (0.65, 0.35, 0.65),
}
PLACE = (
    Param(
        "edge",
        "Kind of span. interior: a span between inner supports. The others are end spans: simply_supported on a wall at the edge, slab_edge without and edge_beam with a beam along the edge, clamped into a stiff wall.",
        kind="choice",
        choices=("interior", *END_SPAN),
        default="interior",
        default_reason="a span between inner supports",
    ),
)


def shear_share(c1: float, c2: float) -> float:
    """Part of the unbalanced moment that shear carries (GB 50007, 8.4.7-3)."""
    return 1.0 - 1.0 / (1.0 + 2.0 / 3.0 * math.sqrt(c1 / c2))


def inner_section(c1: float, c2: float, h0: float) -> tuple[float, float, float]:
    """Perimeter, polar second moment and distance to the most stressed edge of a closed section (P.0.1)."""
    return 2.0 * (c1 + c2), c1 * h0**3 / 6.0 + c1**3 * h0 / 6.0 + c2 * h0 * c1**2 / 2.0, c1 / 2.0


def depth_in_metres(v: dict, calc_id: str) -> tuple[float, float]:
    h, h0 = v["height"] / 1000.0, v["effective_depth"] / 1000.0
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: effective_depth must be below height.",
            hint="effective_depth is the thickness less cover and half a bar.",
        )
    return h, h0


def strip_moments(load: float, v: dict, calc_id: str) -> dict[str, float]:
    """Static moment of a panel and its shares in the column strip and in the middle strip, per metre."""
    along, across, support = v["span"], v["cross_span"], v["support_size"]
    if support >= along or v.get("support_width", 0.0) >= across:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the support is as wide as the span.",
            hint="span and cross_span run from centre to centre of the supports, in m.",
        )
    if max(along, across) > 2.0 * min(along, across) * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: one span is more than twice the other one, so the panel carries in one direction.",
            hint="Calculate a one-way slab for the short span.",
        )
    clear = max(along - support, 0.65 * along)
    total = load * across * clear**2 / 8.0
    support_share, span_share, edge_share = END_SPAN.get(v["edge"], (0.65, 0.35, 0.0))
    strip = min(along, across) / 2.0
    rest = across - strip
    result = {
        "static_moment": total,
        "clear_span": clear,
        "column_strip_width": strip,
        "middle_strip_width": rest,
        "column_support_moment": 0.75 * support_share * total / strip,
        "column_span_moment": 0.60 * span_share * total / strip,
        "middle_support_moment": 0.25 * support_share * total / rest,
        "middle_span_moment": 0.40 * span_share * total / rest,
    }
    if edge_share:
        result["edge_moment"] = edge_share * total / strip
    return result


def bars(v: dict, moment: float, calc_id: str) -> float:
    """Steel in mm2 per metre for a moment in kN m per metre (GB/T 50010, 6.2.10)."""
    fc, fy = CONCRETE[v["concrete"]][0], STEEL[v["steel"]][1]
    alpha, _ = stress_block(v["concrete"])
    h0 = v["effective_depth"]
    limit = limit_depth(v["concrete"], v["steel"])
    use = 2.0 * abs(moment) * 1e3 / (alpha * fc * h0**2)
    if use > 2.0 * limit * (1.0 - 0.5 * limit):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the slab is too thin for {abs(moment):.4g} kN·m/m without steel on the pressed side.",
            hint="Make it thicker or use stronger concrete.",
        )
    return alpha * fc * 1000.0 * h0 * (1.0 - math.sqrt(1.0 - use)) / fy


def least_bars(v: dict) -> float:
    """Smallest steel of one face in mm2 per metre (GB/T 50010, Table 8.5.1)."""
    return side_ratio(v["concrete"], v["steel"]) * 1000.0 * v["height"]
