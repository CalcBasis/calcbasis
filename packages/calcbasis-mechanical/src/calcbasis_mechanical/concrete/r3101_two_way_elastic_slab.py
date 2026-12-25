"""mechanical/R-3101 — Two-way slab by elastic theory: moments and deflection."""

from __future__ import annotations

from functools import cache

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    SCOPE,
)
from ._plate import Plate

CALC_ID = "mechanical/R-3101"
SIDES = ("edge_left", "edge_right", "edge_bottom", "edge_top")
plate_theory = Source(
    title="Theory of thin plates with small deflections (Kirchhoff; see S. Timoshenko and S. Woinowsky-Krieger, "
    "Theory of Plates and Shells, 2nd ed., McGraw-Hill, 1959, chapters 5 and 6)",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Own series solution; checked against the published coefficients of square plates.",
)


def _formula(v, ctx):
    a, b, nu = v["span_a"], v["span_b"], v["poisson"]
    ratio = max(a, b) / min(a, b)
    if ratio > 4.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the long side is {ratio:.3g} times the short side. The limit is 4.",
            hint="Such a slab carries its load across the short side. Design it as a one-way slab.",
        )
    fixed = tuple(v[side] == "fixed" for side in SIDES)
    dead, live = v["dead_load"], v["live_load"]
    total = dead + live
    if total <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the slab has no load.", hint="Enter dead_load or live_load.")
    stiffness = v["modulus"] * 1e3 * (v["thickness"] / 1e3) ** 3 / (12.0 * (1.0 - nu**2))
    whole = Plate(a, b, fixed, total, nu)
    if v["pattern"] == "yes" and live > 0.0 and any(fixed):
        parts = (Plate(a, b, fixed, dead + live / 2.0, nu), Plate(a, b, (False,) * 4, live / 2.0, nu))
    else:
        parts = (whole,)

    @cache
    def field(x, y):
        return tuple(sum(values) for values in zip(*(p.at(x * a, y * b) for p in parts), strict=True))

    def largest(which):
        steps = [i / 8.0 for i in range(1, 8)]
        best = max((field(x, y)[which], x, y) for x in steps for y in steps)
        step = 1.0 / 16.0
        while step > 1.0 / 600.0:
            _, x0, y0 = best
            near = [(x0 + i * step, y0 + j * step) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
            found = max((field(x, y)[which], x, y) for x, y in near if 0.0 < x < 1.0 and 0.0 < y < 1.0)
            if found[0] > best[0] * (1.0 + 1e-12):
                best = found
            else:
                step /= 2.0
        return best

    lift, ma, mb = largest(0), largest(1), largest(2)
    result = {
        "moment_a": ma[0],
        "moment_b": mb[0],
        "deflection": 1e3 * lift[0] / stiffness,
        "place_a": ma[1] * a,
        "place_b": mb[2] * b,
        "aspect_ratio": ratio,
        "span_deflection": min(a, b) * stiffness / lift[0],
    }
    for side, held in enumerate(fixed):
        if held:
            result[SIDES[side].replace("edge", "support")] = -min(
                whole.edge_moment(side, i / 40.0) for i in range(1, 40)
            )
    if ratio >= 3.0:
        ctx.warn(
            "one_way",
            "The long side is at least three times the short side. GB/T 50010, 9.1.1 then lets you design a one-way slab.",
        )
    if min(a, b) * 1e3 / v["thickness"] < 10.0:
        ctx.warn("thick_slab", "The span is less than ten times the thickness. The shear then adds to the deflection.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Two-way slab by elastic theory: moments and deflection",
        version="1.0.0",
        summary="Span moments, moments at the fixed edges and deflection of a rectangular slab under an even load, with each edge simply supported or fixed and with live load on every second panel, by the theory of thin plates.",
        keywords=(
            "two-way slab",
            "plate theory",
            "elastic moments",
            "fixed edge",
            "pattern live load",
            "deflection of a slab",
            "双向板",
            "弹性理论",
            "四边固定",
            "活荷载不利布置",
            "板弯矩系数",
        ),
        inputs=(
            positive("span_a", "Side of the slab from the left to the right edge.", "m", "a"),
            positive("span_b", "Side from the bottom to the top edge.", "m", "b"),
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            Param(
                "edge_left",
                "Left edge, of length b. fixed: a next panel or a stiff wall holds it.",
                kind="choice",
                choices=("simple", "fixed"),
            ),
            Param("edge_right", "Right edge, of length b.", kind="choice", choices=("simple", "fixed")),
            Param("edge_bottom", "Bottom edge, of length a.", kind="choice", choices=("simple", "fixed")),
            Param("edge_top", "Top edge, of length a.", kind="choice", choices=("simple", "fixed")),
            not_negative("dead_load", "Dead load with the own weight, on all panels.", "kPa", "g"),
            not_negative("live_load", "Live load.", "kPa", "q"),
            Param(
                "pattern",
                "yes: the live load may stand on every second panel only, which raises the span moments. For a single slab use no.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="a slab over several panels",
            ),
            positive("modulus", "Modulus of the concrete. Use a lower value for cracks and creep.", "MPa", "E_c"),
            Param(
                "poisson",
                "Lateral strain ratio of the concrete.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="uncracked concrete (GB/T 50010, 4.1.5)",
                hard_min=0.0,
                hard_max=0.3,
            ),
        ),
        outputs=(
            Output("moment_a", "Largest span moment per metre for the bars along a.", "kN*m/m", "m_a"),
            Output("moment_b", "Largest span moment per metre for the bars along b.", "kN*m/m", "m_b"),
            Output("support_left", "Largest top moment at the left edge.", "kN*m/m", "m_l"),
            Output("support_right", "Largest top moment at the right edge.", "kN*m/m", "m_r"),
            Output("support_bottom", "Largest top moment at the bottom edge.", "kN*m/m", "m_d"),
            Output("support_top", "Largest top moment at the top edge.", "kN*m/m", "m_u"),
            Output("deflection", "Largest deflection without cracks.", "mm", "w"),
            Output("span_deflection", "Short span over the deflection.", "1", "n_w"),
            Output("place_a", "Place of m_a, measured from the left edge.", "m", "x_a"),
            Output("place_b", "Place of m_b, measured from the bottom edge.", "m", "y_b"),
            Output("aspect_ratio", "Long side over short side.", "1", "r"),
        ),
        formulas=(
            "∂⁴w/∂x⁴ + 2·∂⁴w/∂x²∂y² + ∂⁴w/∂y⁴ = p/D, D = E_c·h³/[12·(1 − ν²)]",
            "m_x = −D·(∂²w/∂x² + ν·∂²w/∂y²), m_y = −D·(∂²w/∂y² + ν·∂²w/∂x²)",
            "Simple edge: w = 0 and no moment. Fixed edge: w = 0 and no slope",
            "Moments at fixed edges: p = g + q on all panels",
            "Span moments and deflection with the live load on every second panel: p = g + q/2 on the slab with its edges, plus q/2 on the slab with four simple edges",
            "m_a = largest m_x, m_b = largest m_y, n_w = min(a, b)/w",
        ),
        assumptions=(
            "The slab is of even thickness, elastic and not cracked.",
            "The supports do not sink.",
            "The rule for the live load is exact for equal panels, because every second panel up and the others down turns the slab at the inner supports as if it were simply supported.",
            "Corners between simple edges are held down.",
        ),
        limitations=(
            SCOPE,
            "Free edges are not covered.",
            "The edge moments are those at the axis of the support.",
            "Cracks and creep make the real deflection several times larger. Put them into the modulus, or use mechanical/R-2403 for a strip.",
            "Unequal panels need the edge moments of both sides evened out.",
        ),
        sources=(plate_theory,),
        related=(
            "mechanical/R-3102",
            "mechanical/R-3107",
            "mechanical/R-3002",
            "mechanical/R-3001",
        ),
        formula=_formula,
    )
)
