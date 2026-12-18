"""mechanical/G-3607 — deflection of a simply supported beam whose stiffness changes along the span."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3607"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Deflection by the unit-load (virtual work) method, δ = ∫ M·m/(E·I) dx (strength of materials)",
    license_status="public_domain",
    note="M is the bending moment from the loads and m the moment from a unit load at the point where the "
    "deflection is wanted. With a stepped second moment of area the integral is taken segment by segment; "
    "within a segment the integrand is a polynomial of degree 3 at most between load points, so Simpson's "
    "rule on a fine grid is exact to rounding.",
)

_STEPS = 40


def _moment(x, span, w, p):
    """Bending moment at x (N·mm) for uniform load w (N/mm) and midspan point load p (N)."""
    m = w * x * (span - x) / 2.0
    m += p * x / 2.0 if x <= span / 2.0 else p * (span - x) / 2.0
    return m


def _unit(x, a, span):
    return x * (span - a) / span if x <= a else a * (span - x) / span


def deflection_ei(lengths, inertias, w, p, a):
    """E·δ at position a (N/mm, since I is in mm⁴): Simpson integration piece by piece."""
    span = sum(lengths)
    breaks = [0.0]
    for length in lengths:
        breaks.append(breaks[-1] + length)
    cuts = sorted({*breaks, span / 2.0, min(max(a, 0.0), span)})
    total = 0.0
    for left, right in zip(cuts[:-1], cuts[1:], strict=True):
        if right - left <= 0.0:
            continue
        mid = 0.5 * (left + right)
        inertia = next(i for i, b in zip(inertias, breaks[1:], strict=True) if mid <= b)
        h = (right - left) / _STEPS
        acc = 0.0
        for k in range(_STEPS + 1):
            x = left + k * h
            weight = 1.0 if k in (0, _STEPS) else (4.0 if k % 2 else 2.0)
            acc += weight * _moment(x, span, w, p) * _unit(x, a, span)
        total += acc * h / 3.0 / inertia
    return total


def _formula(v, ctx):
    rows = v["segments"]
    if not 1 <= len(rows) <= 20:
        raise CalcError(
            "out_of_scope",
            f"{len(rows)} segment(s) given; this calculation takes 1 to 20.",
            hint="Merge neighbouring segments with nearly the same second moment of area.",
        )
    lengths = [row["length"] * 1000.0 for row in rows]
    inertias = [row["inertia"] for row in rows]
    span = sum(lengths)
    w, p = v["uniform_load"], v["point_load"] * 1000.0
    if w == 0.0 and p == 0.0:
        raise CalcError(
            "invalid_value", "Both loads are zero.", hint="Give a uniform load, a midspan point load or both."
        )
    e = v["elastic_modulus"]
    midspan = deflection_ei(lengths, inertias, w, p, span / 2.0) / e
    best, where = midspan, span / 2.0
    for k in range(1, 200):
        a = span * k / 200.0
        d = deflection_ei(lengths, inertias, w, p, a) / e
        if d > best:
            best, where = d, a
    prismatic_ei = 5.0 * w * span**4 / 384.0 + p * span**3 / 48.0
    equivalent = prismatic_ei / (e * midspan)
    return {
        "max_deflection": best,
        "midspan_deflection": midspan,
        "max_position": where / 1000.0,
        "equivalent_inertia": equivalent,
        "span": span / 1000.0,
        "span_over_deflection": span / best,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a simply supported beam with stepped stiffness",
        version="1.0.0",
        summary=(
            "Deflection of a simply supported beam whose second moment of area changes along the span, such "
            "as a beam with cover plates over the middle part, a tapered girder taken in steps or a beam with "
            "a reduced end section. The unit-load integral is evaluated segment by segment for a uniform load "
            "and a point load at midspan. The uniform inertia that would give the same midspan deflection is "
            "returned too."
        ),
        keywords=(
            "variable section beam",
            "stepped beam deflection",
            "cover plate beam",
            "tapered girder deflection",
            "unit load method",
            "equivalent moment of inertia",
            "numerical integration",
            "non-prismatic beam",
            "变截面梁",
            "挠度",
            "数值积分",
            "等效惯性矩",
            "盖板梁",
        ),
        inputs=(
            Param(
                "segments",
                "Segments from the left support to the right, each with its length and second moment of area. "
                "The lengths add up to the span.",
                kind="table",
                fields=(
                    Param("length", "Length of the segment.", unit="m", **_POS),
                    Param("inertia", "Second moment of area of the segment.", unit="mm**4", **_POS),
                ),
            ),
            Param("uniform_load", "Uniform load over the whole span.", unit="kN/m", symbol="w", hard_min=0.0),
            Param(
                "point_load",
                "Point load at midspan.",
                unit="kN",
                symbol="P",
                default=0.0,
                default_reason="no point load unless you give one",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
        ),
        outputs=(
            Output("max_deflection", "Largest deflection in the span.", "mm", "δ_max"),
            Output("midspan_deflection", "Deflection at midspan.", "mm", "δ_mid"),
            Output(
                "equivalent_inertia",
                "Uniform second moment of area that gives the same midspan deflection.",
                "mm**4",
                "I_eq",
            ),
            Output("max_position", "Position of the largest deflection from the left support.", "m", intermediate=True),
            Output("span", "Span, the sum of the segment lengths.", "m", "L", intermediate=True),
            Output("span_over_deflection", "L/δ_max.", "1", intermediate=True),
        ),
        formulas=(
            "δ(a) = Σ over segments of ∫ M(x)·m(x, a)/(E·I_k) dx",
            "M(x) = w·x·(L − x)/2 + P·x/2  (x ≤ L/2)",
            "m(x, a) = x·(L − a)/L for x ≤ a;   a·(L − x)/L for x > a",
            "I_eq = (5·w·L⁴/384 + P·L³/48)/(E·δ_mid)",
        ),
        assumptions=(
            "Simply supported, elastic, bending deformation only.",
            "The stiffness is constant within each segment; a taper is represented by several steps.",
        ),
        limitations=(
            "Shear deformation is not included (G-3608).",
            "The largest deflection is searched at 199 points along the span.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3601", "mechanical/G-3608", "mechanical/G-3603"),
        formula=_formula,
    )
)
