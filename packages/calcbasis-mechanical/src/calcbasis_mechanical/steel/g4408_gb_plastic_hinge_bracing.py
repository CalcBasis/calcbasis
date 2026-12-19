"""mechanical/G-4408 — GB 50017 lateral support spacing next to a plastic hinge."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4408"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="10.4.2, expressions (10.4.2-1) to (10.4.2-3); 10.4.5",
    note="A lateral support is placed at each plastic hinge of a beam without continuous restraint of the "
    "top flange. For the segment to the next support, with r = M_1/(γ_x·W_x·f): λ_y ≤ (60 − 40·r)·ε_k for "
    "−1 ≤ r ≤ 0.5 and λ_y ≤ (45 − 10·r)·ε_k for 0.5 < r ≤ 1, with λ_y = l_1/i_y; M_1 is the moment at the "
    "support at distance l_1 from the hinge, and r is positive for single curvature over l_1 and negative "
    "for reverse curvature. Splices and connections transmit 1.1 times the largest design moment and not "
    "less than 0.5·γ_x·W_x·f. Method cited; text not reproduced. Checked against a public online copy of the "
    "text of GB 50017-2017 on 2026-12-19.",
)


def slenderness_limit(ratio: float, epsilon: float) -> float:
    """Limit on λ_y for r = M_1/(γ_x·W_x·f) between −1 and 1."""
    if ratio <= 0.5:
        return (60.0 - 40.0 * ratio) * epsilon
    return (45.0 - 10.0 * ratio) * epsilon


def _formula(v, ctx):
    reference = v["plasticity_factor"] * v["section_modulus"] * v["design_strength"] * 1e-6
    ratio = v["far_moment"] / reference
    if abs(ratio) > 1.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"M_1/(γ_x·W_x·f) = {ratio:.3f} lies outside the range −1 to 1 of the expressions.",
            hint="M_1 cannot exceed the hinge moment γ_x·W_x·f; check the moment and the section data.",
        )
    ratio = max(-1.0, min(1.0, ratio))
    epsilon = math.sqrt(235.0 / v["yield_strength"])
    limit = slenderness_limit(ratio, epsilon)
    out = {
        "moment_ratio": ratio,
        "slenderness_limit": limit,
        "largest_spacing": limit * v["radius_of_gyration_y"],
        "connection_moment_floor": 0.5 * reference,
        "reference_moment": reference,
    }
    if v["support_spacing"] is not None:
        out["slenderness"] = v["support_spacing"] / v["radius_of_gyration_y"]
        out["utilisation"] = out["slenderness"] / limit
        if out["utilisation"] > 1.0:
            ctx.warn("spacing_too_large", "The lateral supports are too far apart next to the plastic hinge.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral support spacing at a plastic hinge (GB 50017)",
        version="1.0.0",
        summary=(
            "Largest distance from a plastic hinge to the next lateral support of a beam per GB 50017 clause "
            "10.4.2, from the moment at that support, with the check of a given spacing and the least moment "
            "that splices and connections must transmit under clause 10.4.5."
        ),
        keywords=(
            "GB 50017 plastic hinge lateral support spacing",
            "plastic design lateral bracing slenderness limit",
            "beam lateral restraint plastic hinge",
            "plastic design connection minimum moment",
            "塑性铰 侧向支承间距",
            "塑性设计 侧向支承",
            "塑性铰处长细比限值",
            "塑性设计 连接弯矩",
        ),
        inputs=(
            Param(
                "far_moment",
                "Moment at the lateral support next to the hinge: positive when the segment bends in single "
                "curvature, negative in reverse curvature.",
                unit="kN*m",
                symbol="M_1",
            ),
            Param("section_modulus", "Elastic section modulus about x.", unit="mm**3", symbol="W_x", **_POS),
            Param(
                "plasticity_factor",
                "Plasticity development factor of the section.",
                symbol="γ_x",
                hard_min=1.0,
                hard_max=1.2,
            ),
            Param("design_strength", "Design strength of the steel in bending.", unit="MPa", symbol="f", **_POS),
            Param("yield_strength", "Nominal yield strength, for ε_k.", unit="MPa", symbol="f_y", **_POS),
            Param("radius_of_gyration_y", "Radius of gyration about the weak axis.", unit="mm", symbol="i_y", **_POS),
            Param(
                "support_spacing",
                "Distance from the hinge to the next lateral support, to be checked.",
                unit="mm",
                symbol="l_1",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("largest_spacing", "Largest allowed distance to the next lateral support.", "mm", "l_1,max"),
            Output("slenderness_limit", "Limit on the weak-axis slenderness of the segment.", "1", "[λ_y]"),
            Output("slenderness", "Weak-axis slenderness of the segment, l_1/i_y.", "1", "λ_y"),
            Output("utilisation", "λ_y divided by its limit.", "1", "λ_y/[λ_y]"),
            Output(
                "connection_moment_floor", "Least moment for splices and connections, 0.5·γ_x·W_x·f.", "kN*m", "M_j,min"
            ),
            Output("moment_ratio", "M_1/(γ_x·W_x·f).", "1", "r", intermediate=True),
            Output("reference_moment", "γ_x·W_x·f.", "kN*m", "M_0", intermediate=True),
        ),
        formulas=(
            "r = M_1/(γ_x·W_x·f), λ_y = l_1/i_y",
            "−1 ≤ r ≤ 0.5: λ_y ≤ (60 − 40·r)·ε_k",
            "0.5 < r ≤ 1: λ_y ≤ (45 − 10·r)·ε_k",
            "ε_k = √(235/f_y)",
            "M_j,min = 0.5·γ_x·W_x·f",
        ),
        assumptions=("A lateral support is provided at the hinge itself.",),
        limitations=(
            "For beams whose top flange is not held along its length. A beam with a slab on the tension flange "
            "follows clause 10.4.3 instead (see G-3211 for the normalised slenderness).",
            "Segments without a hinge are checked for lateral-torsional buckling by chapters 6 and 8.",
            "The force in the lateral supports is taken from clause 7.5.1 (G-4407).",
            "Connections must also transmit 1.1 times the largest design moment at their position.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-4505", "mechanical/G-4504", "mechanical/G-4407", "mechanical/G-3211"),
        formula=_formula,
    )
)
