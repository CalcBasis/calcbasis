"""mechanical/G-3603 — continuous beam with unequal spans under uniform loads, by the three-moment equation."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3603"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Clapeyron's theorem of three moments for continuous beams (structural analysis)",
    license_status="public_domain",
    note="For a prismatic beam on unyielding supports with uniform load on each span: M_(k−1)·L_k + "
    "2·M_k·(L_k + L_(k+1)) + M_(k+1)·L_(k+1) = −(w_k·L_k³ + w_(k+1)·L_(k+1)³)/4, with zero moment at the simply "
    "supported ends. Shears, span moments and deflections follow from statics of each span.",
)


def support_moments(lengths: list[float], loads: list[float]) -> list[float]:
    """Moments at all supports (sagging positive, so interior values are negative), ends simply supported."""
    n = len(lengths)
    if n == 1:
        return [0.0, 0.0]
    size = n - 1
    lower, diag, upper, rhs = [0.0] * size, [0.0] * size, [0.0] * size, [0.0] * size
    for k in range(size):
        left, right = lengths[k], lengths[k + 1]
        lower[k], diag[k], upper[k] = left, 2.0 * (left + right), right
        rhs[k] = -(loads[k] * left**3 + loads[k + 1] * right**3) / 4.0
    for k in range(1, size):
        factor = lower[k] / diag[k - 1]
        diag[k] -= factor * upper[k - 1]
        rhs[k] -= factor * rhs[k - 1]
    inner = [0.0] * size
    inner[-1] = rhs[-1] / diag[-1]
    for k in range(size - 2, -1, -1):
        inner[k] = (rhs[k] - upper[k] * inner[k + 1]) / diag[k]
    return [0.0, *inner, 0.0]


def analyse(lengths: list[float], loads: list[float]) -> dict[str, list[float]]:
    """Support moments, reactions, end shears, largest span moments and deflection·E·I of each span."""
    moments = support_moments(lengths, loads)
    left_shear, right_shear, span_moment, defl_ei = [], [], [], []
    for k, (length, w) in enumerate(zip(lengths, loads, strict=True)):
        m_left, m_right = moments[k], moments[k + 1]
        v_left = w * length / 2.0 + (m_right - m_left) / length
        left_shear.append(v_left)
        right_shear.append(w * length - v_left)
        best = max(m_left, m_right)
        if w > 0.0 and 0.0 < v_left / w < length:
            best = max(best, m_left + v_left**2 / (2.0 * w))
        span_moment.append(best)
        worst = 0.0
        for i in range(1, 400):
            x = length * i / 400.0
            y = w * x * (length**3 - 2.0 * length * x**2 + x**3) / 24.0
            y += x * (length - x) / (6.0 * length) * (m_left * (2.0 * length - x) + m_right * (length + x))
            worst = max(worst, abs(y))
        defl_ei.append(worst)
    reactions = [left_shear[0]]
    reactions += [right_shear[k] + left_shear[k + 1] for k in range(len(lengths) - 1)]
    reactions.append(right_shear[-1])
    return {
        "moments": moments,
        "reactions": reactions,
        "left_shear": left_shear,
        "right_shear": right_shear,
        "span_moment": span_moment,
        "defl_ei": defl_ei,
    }


def _formula(v, ctx):
    rows = v["spans"]
    if not 2 <= len(rows) <= 12:
        raise CalcError(
            "out_of_scope",
            f"{len(rows)} span(s) given; this calculation takes 2 to 12 spans.",
            hint="For a single span use mechanical/G-3601.",
        )
    lengths = [row["length"] * 1000.0 for row in rows]
    loads = [row["load"] for row in rows]
    if all(w == 0.0 for w in loads):
        raise CalcError("invalid_value", "All spans are unloaded.", hint="Give a load on at least one span.")
    r = analyse(lengths, loads)
    hogging = max(-m for m in r["moments"])
    sagging = max(r["span_moment"])
    out = {
        "max_support_moment": hogging / 1.0e6,
        "max_span_moment": max(sagging, 0.0) / 1.0e6,
        "max_shear": max(abs(s) for s in r["left_shear"] + r["right_shear"]) / 1000.0,
        "max_reaction": max(r["reactions"]) / 1000.0,
        "min_reaction": min(r["reactions"]) / 1000.0,
        "first_support_moment": -r["moments"][1] / 1.0e6,
    }
    if out["min_reaction"] < 0.0:
        ctx.warn(
            "uplift_at_support",
            f"A support reaction is negative ({out['min_reaction']:.1f} kN): the beam must be held down there, or "
            "it lifts off and this analysis no longer holds.",
        )
    e, inertia = v["elastic_modulus"], v["inertia"]
    if (e is None) != (inertia is None):
        raise CalcError(
            "missing_input",
            "Give both elastic_modulus and inertia to get the deflection, or neither.",
            hint="E is about 200,000 to 210,000 MPa for steel, depending on the standard.",
        )
    if e is not None:
        out["max_deflection"] = max(r["defl_ei"]) / (e * inertia)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Continuous beam with unequal spans (three-moment equation)",
        version="1.0.0",
        summary=(
            "Support moments, span moments, shears, reactions and deflection of a continuous beam with 2 to 12 "
            "spans of any lengths, each carrying its own uniform load, solved exactly by the three-moment "
            "equation. The ends are simply supported and the beam has the same stiffness throughout. Leave a "
            "span's load at zero to study pattern loading."
        ),
        keywords=(
            "continuous beam",
            "three-moment equation",
            "Clapeyron",
            "unequal spans",
            "support moment",
            "hogging moment",
            "pattern loading",
            "multi-span beam",
            "连续梁",
            "三弯矩方程",
            "不等跨",
            "支座弯矩",
            "跨中弯矩",
        ),
        inputs=(
            Param(
                "spans",
                "Spans from left to right.",
                kind="table",
                fields=(
                    Param("length", "Span length.", unit="m", **_POS),
                    Param("load", "Uniform load on the span (zero for an unloaded span).", unit="kN/m", hard_min=0.0),
                ),
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity, for the deflection. Optional; no default because standards differ.",
                unit="MPa",
                symbol="E",
                required=False,
                **_POS,
            ),
            Param(
                "inertia",
                "Second moment of area, the same in all spans, for the deflection. Optional.",
                unit="mm**4",
                symbol="I",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("max_support_moment", "Largest hogging moment over a support (magnitude).", "kN*m", "M_s"),
            Output("max_span_moment", "Largest sagging moment in any span.", "kN*m", "M_f"),
            Output("max_shear", "Largest shear force.", "kN", "V_max"),
            Output("max_reaction", "Largest support reaction.", "kN", "R_max"),
            Output("max_deflection", "Largest deflection in any span (when E and I are given).", "mm", "δ_max"),
            Output("min_reaction", "Smallest support reaction; negative means uplift.", "kN", intermediate=True),
            Output(
                "first_support_moment",
                "Hogging moment over the first interior support (magnitude).",
                "kN*m",
                intermediate=True,
            ),
        ),
        formulas=(
            "M_(k−1)·L_k + 2·M_k·(L_k + L_(k+1)) + M_(k+1)·L_(k+1) = −(w_k·L_k³ + w_(k+1)·L_(k+1)³)/4",
            "end moments M_0 = M_n = 0",
            "left shear of span k: V = w_k·L_k/2 + (M_k − M_(k−1))/L_k",
            "span moment: M_(k−1) + V²/(2·w_k)",
        ),
        assumptions=(
            "Elastic, prismatic beam on rigid supports that can also hold the beam down.",
            "Each span is loaded uniformly over its whole length.",
        ),
        limitations=(
            "Point loads, partial loads, built-in ends, cantilever overhangs and support settlement are not covered.",
            "The deflection is found by sampling each span at 400 points, which is accurate to well within 0.1 %.",
            "Plastic redistribution of moments is not applied.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3601", "mechanical/G-3602"),
        formula=_formula,
    )
)
