"""mechanical/J-3701 — thrust line and least thickness of a masonry arch."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import wrong

CALC_ID = "mechanical/J-3701"


_JOINTS = 180
_GOLD = (math.sqrt(5.0) - 1.0) / 2.0


def _joints(radius, thickness, angle, weight, load):
    """For each joint: cosine and sine of its angle, load from the crown to it, and moment of that load."""
    centroid = radius + thickness**2 / (12.0 * radius)
    ring, out = weight * thickness * radius, []
    for i in range(1, _JOINTS + 1):
        a = angle * i / _JOINTS
        c, s = math.cos(a), math.sin(a)
        moment = ring * centroid * (1.0 - c) + load * (radius * s) ** 2 / 2.0
        out.append((c, s, ring * a + load * radius * s, moment))
    return out


def _room(thrust, joints, inner, outer):
    """Room left for the point where the thrust crosses the crown; negative when no thrust line fits."""
    low, high = thrust * inner, thrust * outer
    for c, s, vertical, moment in joints:
        lever = thrust * c + vertical * s
        low, high = max(low, inner * lever - moment), min(high, outer * lever - moment)
    return high - low


def _best(radius, thickness, angle, weight, load):
    """Thrust with the most room, that room, and an upper bound of the thrust."""
    joints = _joints(radius, thickness, angle, weight, load)
    inner, outer = radius - thickness / 2.0, radius + thickness / 2.0
    low, high = 0.0, 3.0 * joints[-1][2] / math.tan(angle / 2.0)
    top = high
    x, y = high - _GOLD * (high - low), low + _GOLD * (high - low)
    at_x, at_y = _room(x, joints, inner, outer), _room(y, joints, inner, outer)
    for _ in range(40):
        if at_x > at_y:
            high, y, at_y = y, x, at_x
            x = high - _GOLD * (high - low)
            at_x = _room(x, joints, inner, outer)
        else:
            low, x, at_x = x, y, at_y
            y = low + _GOLD * (high - low)
            at_y = _room(y, joints, inner, outer)
    middle = (low + high) / 2.0
    return middle, _room(middle, joints, inner, outer), top, (joints, inner, outer)


def _formula(v, ctx):
    span, rise, thickness = v["span"], v["rise"], v["thickness"]
    if rise > span / 2.0 * (1.0 + 1e-9):
        raise wrong(CALC_ID, "the rise is above half the span.", "Give the rise of the centre line, at most L/2.")
    radius = (span**2 / 4.0 + rise**2) / (2.0 * rise)
    angle = 2.0 * math.atan(2.0 * rise / span)
    if thickness >= radius:
        raise wrong(CALC_ID, "the ring is as thick as its radius.", "Check thickness, span and rise.")
    low, high = 0.0, radius
    for _ in range(30):
        middle = (low + high) / 2.0
        if _best(radius, middle, angle, v["unit_weight"], v["load"])[1] >= 0.0:
            high = middle
        else:
            low = middle
    least = high
    joints = _joints(radius, thickness, angle, v["unit_weight"], v["load"])
    out = {
        "least_thickness": least,
        "safety": thickness / least,
        "reaction": joints[-1][2],
        "radius": radius,
        "half_angle": math.degrees(angle),
    }
    if thickness < least:
        ctx.warn(
            "no_thrust_line", "No thrust line fits inside this ring: the arch falls under its own weight and load."
        )
        return out
    if thickness < 2.0 * least:
        ctx.warn("thin_ring", "The ring is less than twice as thick as its limit. Small movements can bring it down.")
    best, _, top, shape = _best(radius, thickness, angle, v["unit_weight"], v["load"])
    joints, inner, outer = shape
    # A straight strut inside of the ring stays there however hard the abutments push.
    strut = outer * joints[-1][0] >= inner
    while not strut and _room(top, *shape) >= 0.0:
        top *= 2.0
    ends = []
    for outside in (0.0,) if strut else (0.0, top):
        a, b = outside, best
        for _ in range(45):
            middle = (a + b) / 2.0
            if _room(middle, *shape) >= 0.0:
                b = middle
            else:
                a = middle
        ends.append(b)
    out["least_thrust"] = ends[0]
    if strut:
        ctx.warn(
            "strut_fits",
            "A straight strut fits inside this ring, so geometry sets no largest thrust. Check the strength and the abutments.",
        )
    else:
        out["largest_thrust"] = ends[1]
    out["crown_stress"] = ends[0] / thickness / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thrust line and least thickness of a masonry arch",
        version="1.0.0",
        summary="Least thickness for which a thrust line fits inside a semicircular or segmental arch under its own weight and an even load, with the smallest and largest thrust.",
        keywords=(
            "masonry arch",
            "thrust line",
            "line of thrust",
            "minimum thickness",
            "semicircular arch",
            "segmental arch",
            "voussoir",
            "砖拱",
            "石拱",
            "压力线",
            "推力线",
            "半圆拱",
            "弓形拱",
            "最小厚度",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "span",
                "Span of the centre line of the arch.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rise",
                "Rise of the centre line. Half the span makes a semicircle.",
                unit="m",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness", "Thickness of the arch ring.", unit="m", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "unit_weight",
                "Unit weight of the masonry.",
                unit="kN/m**3",
                symbol="γ_m",
                required=False,
                default=20.0,
                default_reason="brick and common stone",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load",
                "Even load on the plan, per metre width of the arch.",
                unit="kPa",
                symbol="q",
                required=False,
                default=0.0,
                default_reason="own weight only",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("least_thickness", "Least thickness of the ring.", "m", "t_min"),
            Output("safety", "Geometric safety: thickness over the least thickness.", "1", "n_t"),
            Output("least_thrust", "Smallest thrust, when the abutments give way.", "kN/m", "H_min"),
            Output(
                "largest_thrust",
                "Largest thrust, when the abutments push in. Not given when a straight strut fits inside the ring.",
                "kN/m",
                "H_max",
            ),
            Output("reaction", "Upright reaction at each side.", "kN/m", "V"),
            Output("radius", "Radius of the centre line.", "m", "R"),
            Output("half_angle", "Half of the angle at the centre.", "deg", "α"),
            Output("crown_stress", "Mean compression at the crown under the smallest thrust.", "MPa", "σ_c"),
        ),
        formulas=(
            "R = (L²/4 + f²)/(2·f)",
            "ρ(θ) = (H·ρ_0 + S(θ))/(H·cos θ + V(θ)·sin θ)",
            "R − t/2 ≤ ρ(θ) ≤ R + t/2 for 0 ≤ θ ≤ α",
            "n_t = t/t_min",
        ),
        assumptions=(
            "Masonry without tension, with unlimited compressive strength, whose joints do not slide (Heyman).",
            "Joints point to the centre of the circle, and the arch is one metre wide.",
            "The even load acts on the plan of the centre line; both sides carry the same.",
        ),
        limitations=(
            "Only loads that are the same on both sides. A load on one half needs a thicker ring.",
            "Fill beside the arch and its spread of loads are not included.",
            "Check the abutments for the thrust with mechanical/J-3702.",
        ),
        sources=(
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="thrust line",
                note="Moments of the load between the crown and a joint about the centre of the circle place the thrust in that joint.",
            ),
            Source(
                title="Static upper/lower thrust and kinematic work balance stationarity for least-thickness circular masonry arch optimization",
                publisher="G. Cocchetti and E. Rizzi, Journal of Optimization Theory and Applications 187",
                license_status="open_license",
                year=2020,
                section="Tables 3 and 4",
                url="https://doi.org/10.1007/s10957-020-01772-0",
                note="Published least thicknesses for half angles of 60 to 140 degrees, open access (CC BY 4.0).",
            ),
        ),
        related=(
            "mechanical/J-3702",
            "mechanical/J-3704",
            "mechanical/J-3002",
        ),
        formula=_formula,
    )
)
