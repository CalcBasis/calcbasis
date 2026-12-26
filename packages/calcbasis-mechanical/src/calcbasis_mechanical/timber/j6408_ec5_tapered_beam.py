"""mechanical/J-6408 — tapered timber beam under an even load (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, F_MD, F_VD, TIMBER_STATICS, WIDTH, en1995, missing, wrong

CALC_ID = "mechanical/J-6408"


def _formula(v, ctx):
    low, high, span, width = v["end_depth"], v["largest_depth"], v["span"], v["width"]
    if low >= high:
        raise wrong(CALC_ID, "end_depth must be below largest_depth.", "A beam of even depth is mechanical/J-6403.")
    double, squeezed = v["shape"] == "double", v["tapered_edge"] == "compression"
    across = v["bearing_strength_90" if squeezed else "tension_strength_90"]
    if across is None:
        raise missing(
            CALC_ID,
            "the strength across the grain is missing.",
            "A compressed tapered edge needs bearing_strength_90, a stretched one tension_strength_90.",
        )
    place = span * low / (2.0 * high if double else low + high)
    tangent = (high - low) / (1000.0 * span * (0.5 if double else 1.0))
    depth = low + 1000.0 * place * tangent
    moment = v["load"] * place * (span - place) / 2.0
    stress = 6e6 * moment / (width * depth**2)
    bending = v["bending_strength"]
    sliding = (1.5 if squeezed else 0.75) * v["shear_strength"]
    factor = 1.0 / math.sqrt(1.0 + (bending * tangent / sliding) ** 2 + (bending * tangent**2 / across) ** 2)
    use = stress / (factor * bending)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The bending stress along the tapered edge is too high.")
    return {
        "critical_position": place,
        "critical_depth": depth,
        "taper_angle": math.degrees(math.atan(tangent)),
        "moment": moment,
        "bending_stress": stress,
        "taper_factor": factor,
        "tapered_strength": factor * bending,
        "utilization": use,
        "apex_stress": 6e6 * v["load"] * span**2 / 8.0 / (width * high**2) if double else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tapered timber beam under an even load (Eurocode 5)",
        version="1.0.0",
        summary="Finds the section with the largest bending stress in a beam with one or two slopes and checks both edges, with the lower strength along the tapered edge.",
        keywords=(
            "tapered beam",
            "single tapered beam",
            "double tapered beam",
            "glulam",
            "km,alpha",
            "变截面梁",
            "单坡梁",
            "双坡梁",
            "胶合木",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "shape",
                "single: the depth grows from one support to the other. double: the depth is largest at midspan.",
                kind="choice",
                choices=("single", "double"),
            ),
            WIDTH,
            Param(
                "end_depth", "Depth at the lower end.", unit="mm", symbol="h_s", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "largest_depth",
                "Depth at the high end, or at midspan of a double slope.",
                unit="mm",
                symbol="h_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("span", "Span.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "load", "Design load along the span.", unit="kN/m", symbol="q_d", hard_min=0.0, hard_min_exclusive=True
            ),
            F_MD,
            F_VD,
            Param(
                "tapered_edge",
                "Stress along the tapered edge. compression: the slope is on top of a simple beam. tension: it is at the bottom.",
                kind="choice",
                choices=("compression", "tension"),
                required=False,
                default="compression",
                default_reason="slope on top",
            ),
            Param(
                "bearing_strength_90",
                "Design compressive strength across the grain.",
                unit="MPa",
                symbol="f_c,90,d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension_strength_90",
                "Design tensile strength across the grain.",
                unit="MPa",
                symbol="f_t,90,d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("critical_position", "Distance of the critical section from the lower end.", "m", "x_0"),
            Output("critical_depth", "Depth there.", "mm", "h_x"),
            Output("taper_angle", "Slope of the tapered edge to the grain.", "deg", "α"),
            Output("moment", "Moment in the critical section.", "kN*m", "M_d"),
            Output("bending_stress", "Bending stress there.", "MPa", "σ_m,d"),
            Output("taper_factor", "Factor for the strength along the tapered edge.", "1", "k_m,α"),
            Output("tapered_strength", "Bending strength along the tapered edge.", "MPa", "f_m,α,d"),
            Output("utilization", "Largest utilization.", "1", "U"),
            Output(
                "apex_stress",
                "Bending stress at the largest depth of a double slope without the factor of the apex, else 0.",
                "MPa",
                "σ_ap",
            ),
        ),
        formulas=(
            "x_0 = l·h_s/(h_s + h_1) (single), l·h_s/(2·h_1) (double)",
            "M_d = q_d·x_0·(l - x_0)/2, σ_m,d = 6·M_d/(b·h_x²)",
            "k_m,α = 1/√(1 + (f_m,d·tan α/(1.5·f_v,d))² + (f_m,d·tan²α/f_c,90,d)²) (compression)",
            "tension: 0.75·f_v,d and f_t,90,d take the place of 1.5·f_v,d and f_c,90,d",
            "σ_m,d ≤ k_m,α·f_m,d at the tapered edge, ≤ f_m,d at the other",
        ),
        assumptions=(
            "Simple beam with an even load along the span and a straight slope.",
            "The grain runs along the straight edge.",
        ),
        limitations=(
            EC5_SCOPE,
            "At the top of a double slope the stress is higher and tension across the grain appears: check it with mechanical/J-6409.",
            "Check the shear at the lower end with mechanical/J-6404 and tipping with mechanical/J-6407.",
            "Take the size factor k_h for the depth at the critical section.",
        ),
        sources=(
            en1995("6.4.2", "Equations 6.37 to 6.40."),
            TIMBER_STATICS,
        ),
        related=(
            "mechanical/J-6409",
            "mechanical/J-6403",
            "mechanical/J-6407",
            "mechanical/J-6706",
        ),
        formula=_formula,
    )
)
