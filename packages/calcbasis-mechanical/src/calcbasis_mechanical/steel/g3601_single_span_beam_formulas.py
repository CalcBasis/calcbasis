"""mechanical/G-3601 — moments, shears and deflections of single-span beams for common loads and supports."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3601"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
_UNIFORM = ("simple_uniform", "cantilever_uniform", "fixed_uniform", "propped_uniform")
CASES = (
    "simple_uniform",
    "simple_point_midspan",
    "simple_point_anywhere",
    "cantilever_uniform",
    "cantilever_point_end",
    "fixed_uniform",
    "fixed_point_midspan",
    "propped_uniform",
    "propped_point_midspan",
)

MECHANICS = Source(
    title="Beam formulae for single spans (strength of materials; Euler-Bernoulli beam theory)",
    license_status="public_domain",
    note="Closed-form results for prismatic beams from integrating E·I·y″ = M with the boundary conditions of "
    "each case. The same results are tabulated in every structural handbook.",
)


def beam_case(case: str, span: float, w: float = 0.0, p: float = 0.0, a: float | None = None) -> dict[str, float]:
    """Span moment, support moment, largest shear and the deflection times E·I, in consistent units."""
    if case == "simple_uniform":
        return {"span": w * span**2 / 8, "support": 0.0, "shear": w * span / 2, "defl_ei": 5 * w * span**4 / 384}
    if case == "simple_point_midspan":
        return {"span": p * span / 4, "support": 0.0, "shear": p / 2, "defl_ei": p * span**3 / 48}
    if case == "simple_point_anywhere":
        b = span - a
        m = min(a, b)
        return {
            "span": p * a * b / span,
            "support": 0.0,
            "shear": p * max(a, b) / span,
            "defl_ei": p * m * (span**2 - m**2) ** 1.5 / (9 * math.sqrt(3) * span),
        }
    if case == "cantilever_uniform":
        return {"span": 0.0, "support": w * span**2 / 2, "shear": w * span, "defl_ei": w * span**4 / 8}
    if case == "cantilever_point_end":
        return {"span": 0.0, "support": p * span, "shear": p, "defl_ei": p * span**3 / 3}
    if case == "fixed_uniform":
        return {
            "span": w * span**2 / 24,
            "support": w * span**2 / 12,
            "shear": w * span / 2,
            "defl_ei": w * span**4 / 384,
        }
    if case == "fixed_point_midspan":
        return {"span": p * span / 8, "support": p * span / 8, "shear": p / 2, "defl_ei": p * span**3 / 192}
    if case == "propped_uniform":
        x = span * (1 + math.sqrt(33)) / 16
        return {
            "span": 9 * w * span**2 / 128,
            "support": w * span**2 / 8,
            "shear": 5 * w * span / 8,
            "defl_ei": w * x * (span**3 - 3 * span * x**2 + 2 * x**3) / 48,
        }
    return {
        "span": 5 * p * span / 32,
        "support": 3 * p * span / 16,
        "shear": 11 * p / 16,
        "defl_ei": p * span**3 / (48 * math.sqrt(5)),
    }


def _formula(v, ctx):
    case, span = v["case"], v["span"] * 1000.0
    w = p = 0.0
    a = None
    if case in _UNIFORM:
        if v["uniform_load"] is None:
            raise CalcError(
                "missing_input",
                "uniform_load is needed for this case.",
                hint="Give the load per unit length, self-weight included if it matters.",
            )
        w = v["uniform_load"]
    else:
        if v["point_load"] is None:
            raise CalcError("missing_input", "point_load is needed for this case.", hint="Give the concentrated load.")
        p = v["point_load"] * 1000.0
        if case == "simple_point_anywhere":
            if v["load_position"] is None:
                raise CalcError(
                    "missing_input",
                    "load_position is needed for simple_point_anywhere.",
                    hint="Give the distance of the load from the left support.",
                )
            a = v["load_position"] * 1000.0
            if a >= span:
                raise CalcError(
                    "out_of_scope",
                    "load_position must be less than the span.",
                    hint="Measure the position from the left support along the span.",
                )
    r = beam_case(case, span, w, p, a)
    out = {
        "max_moment": max(r["span"], r["support"]) / 1.0e6,
        "max_shear": r["shear"] / 1000.0,
        "span_moment": r["span"] / 1.0e6,
        "support_moment": r["support"] / 1.0e6,
    }
    e, inertia = v["elastic_modulus"], v["inertia"]
    if (e is None) != (inertia is None):
        raise CalcError(
            "missing_input",
            "Give both elastic_modulus and inertia to get the deflection, or neither.",
            hint="E is about 200,000 to 210,000 MPa for steel, depending on the standard.",
        )
    if e is not None:
        out["max_deflection"] = r["defl_ei"] / (e * inertia)
        if out["max_deflection"] > 0.0:
            out["span_to_deflection"] = span / out["max_deflection"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Single-span beam formulae: moment, shear and deflection",
        version="1.0.0",
        summary=(
            "Largest bending moment, shear and deflection of a single-span beam for the common combinations of "
            "support and load: simply supported, cantilever, fixed at both ends, and fixed at one end with a "
            "prop at the other, under uniform load or a point load. Moments are given separately for the span "
            "and for the fixed support. Results for several loads on the same beam can be added only where they "
            "occur at the same place."
        ),
        keywords=(
            "beam formulas",
            "simply supported beam",
            "cantilever",
            "fixed-end beam",
            "propped cantilever",
            "maximum moment",
            "beam deflection",
            "wL2/8",
            "5wL4/384EI",
            "梁内力",
            "梁挠度",
            "简支梁",
            "悬臂梁",
            "固端梁",
            "弯矩剪力",
        ),
        inputs=(
            Param(
                "case",
                "Support and load: simple_ (pinned both ends), cantilever_, fixed_ (both ends built in) or "
                "propped_ (one end built in, the other on a simple support), with _uniform load over the whole "
                "span or a _point load at midspan, at the free end, or anywhere on a simple span.",
                kind="choice",
                choices=CASES,
            ),
            Param("span", "Span, or length of a cantilever.", unit="m", symbol="L", **_POS),
            Param(
                "uniform_load",
                "Load per unit length, for the uniform cases.",
                unit="kN/m",
                symbol="w",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "point_load",
                "Concentrated load, for the point-load cases.",
                unit="kN",
                symbol="P",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "load_position",
                "Distance of the point load from the left support, for simple_point_anywhere.",
                unit="m",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity, for the deflection. Optional; no default because standards differ "
                "(200,000 to 210,000 MPa for steel).",
                unit="MPa",
                symbol="E",
                required=False,
                **_POS,
            ),
            Param(
                "inertia",
                "Second moment of area about the axis of bending, for the deflection. Optional.",
                unit="mm**4",
                symbol="I",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("max_moment", "Largest bending moment in magnitude.", "kN*m", "M_max"),
            Output("max_shear", "Largest shear force, which is also the largest reaction.", "kN", "V_max"),
            Output("max_deflection", "Largest deflection (when E and I are given).", "mm", "δ_max"),
            Output("span_to_deflection", "L/δ_max.", "1"),
            Output("span_moment", "Largest sagging moment in the span.", "kN*m", intermediate=True),
            Output("support_moment", "Hogging moment at the built-in support (magnitude).", "kN*m", intermediate=True),
        ),
        formulas=(
            "simple, uniform: M = w·L²/8,   V = w·L/2,   δ = 5·w·L⁴/(384·E·I)",
            "simple, point at midspan: M = P·L/4,   V = P/2,   δ = P·L³/(48·E·I)",
            "simple, point at a (b = L − a): M = P·a·b/L,   V = P·max(a, b)/L",
            "δ = P·m·(L² − m²)^(3/2)/(9·√3·E·I·L),   m = min(a, b)",
            "cantilever, uniform: M = w·L²/2,   V = w·L,   δ = w·L⁴/(8·E·I)",
            "cantilever, point at end: M = P·L,   V = P,   δ = P·L³/(3·E·I)",
            "fixed, uniform: M = w·L²/12 at supports, w·L²/24 in span,   δ = w·L⁴/(384·E·I)",
            "fixed, point at midspan: M = P·L/8,   V = P/2,   δ = P·L³/(192·E·I)",
            "propped, uniform: M = w·L²/8 at the fixed end, 9·w·L²/128 in span,   V = 5·w·L/8,   δ = w·L⁴/(184.6·E·I)",
            "propped, point at midspan: M = 3·P·L/16 at the fixed end, 5·P·L/32 in span,   V = 11·P/16",
            "propped, point at midspan: δ = P·L³/(48·√5·E·I)",
        ),
        assumptions=(
            "Prismatic, elastic beam; deflection from bending only, without shear deformation.",
            "Built-in supports are fully rigid, which real connections rarely are.",
        ),
        limitations=(
            "Continuous beams, partial loads and several point loads are not covered.",
            "No strength or stability check is made; use the member checks of the design standard.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3606", "mechanical/G-3409", "mechanical/G-3101"),
        formula=_formula,
    )
)
