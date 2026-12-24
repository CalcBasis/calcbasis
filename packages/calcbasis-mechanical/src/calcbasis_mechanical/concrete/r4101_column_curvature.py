"""mechanical/R-4101 — Moment of a slender column from its own bending (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)
from ._column import (
    AXIAL,
    DEPTH_0,
    check_section,
    extra_eccentricity,
)

CALC_ID = "mechanical/R-4101"


def _formula(v, ctx):
    check_section(v["effective_depth"], v["height"], CALC_ID)
    h, h0, fc = v["height"], v["effective_depth"], CONCRETE[v["concrete"]][0]
    round_ = v["shape"] == "circle"
    if round_ == (v["width"] is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a rectangle needs width, a circle has none.",
            hint="height is the diameter of a round column.",
        )
    area = math.pi * h**2 / 4.0 if round_ else v["width"] * h
    small, large, force, length = v["smaller_moment"], v["larger_moment"], v["force"] * 1000.0, v["length"] * 1000.0
    if small > large:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: smaller_moment is above larger_moment.",
            hint="Swap the two ends of the column.",
        )
    ratio = small / large * (1.0 if v["curvature"] == "single" else -1.0)
    axial = force / (fc * area)
    radius = h / 4.0 if round_ else h / math.sqrt(12.0)
    slenderness, limit = length / radius, 34.0 - 12.0 * ratio
    result = {"end_ratio": ratio, "axial_ratio": axial, "slenderness": slenderness, "slenderness_limit": limit}
    extra = extra_eccentricity(h)
    curve = min(0.5 / axial, 1.0)
    uneven = max(0.7 + 0.3 * ratio, 0.7)
    raised = 1.0 + (length / h) ** 2 * curve / (1300.0 * (large * 1e6 / force + extra) / h0)
    free = ratio <= 0.9 and axial <= 0.9 and slenderness <= limit * (1.0 + 1e-12)
    factor = 1.0 if free else max(uneven * raised, 1.0)
    result.update(
        {
            "extra_eccentricity": extra,
            "curvature_factor": curve,
            "end_factor": uneven,
            "magnifier": raised,
            "needed": 0.0 if free else 1.0,
            "total_factor": factor,
            "design_moment": factor * large,
        }
    )
    if axial > 1.0:
        ctx.warn("section_too_small", "The force alone is above f_c·A. Use a larger section.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moment of a slender column from its own bending (GB/T 50010)",
        version="1.0.0",
        summary="Decides whether the bending of a concrete column between its ends raises its moment, and gives the raised design moment, to GB/T 50010, 6.2.3 and 6.2.4.",
        keywords=(
            "second order",
            "P-delta",
            "slender column",
            "moment magnifier",
            "curvature",
            "二阶效应",
            "P-δ效应",
            "弯矩增大系数",
            "偏心距调节系数",
            "挠曲二阶",
            "长柱",
            "GB 50010",
        ),
        inputs=(
            AXIAL,
            not_negative(
                "smaller_moment",
                "Smaller moment at one end of the column, without sign, with the effect of sway in it.",
                "kN*m",
                "M_1",
            ),
            positive(
                "larger_moment",
                "Larger moment at the other end, without sign, with the effect of sway in it.",
                "kN*m",
                "M_2",
            ),
            Param(
                "curvature",
                "single: both end moments bend the column to the same side. double: the moment changes its sign along the column.",
                kind="choice",
                choices=("single", "double"),
            ),
            positive("length", "Length of the column between its supports in this direction.", "m", "l_c"),
            Param(
                "shape",
                "Shape of the section. For circle, height is the diameter.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="the usual column",
            ),
            positive("width", "Side of the rectangle at right angles to the plane of bending.", "mm", "b", False),
            positive("height", "Side in the plane of bending, or the diameter.", "mm", "h"),
            DEPTH_0,
            CONCRETE_GRADE,
        ),
        outputs=(
            Output("design_moment", "Design moment for the section.", "kN*m", "M"),
            Output("total_factor", "Factor on the larger end moment.", "1", "k_M"),
            Output("needed", "1 if the bending of the column counts, 0 if not.", "1", "k_s"),
            Output("end_factor", "Factor for unequal end moments.", "1", "C_m"),
            Output("magnifier", "Magnifier of the moment.", "1", "η_ns"),
            Output("curvature_factor", "Factor for the curvature.", "1", "ζ_c"),
            Output("extra_eccentricity", "Extra eccentricity.", "mm", "e_a"),
            Output("slenderness", "Length over radius of gyration.", "1", "r_l"),
            Output("slenderness_limit", "Slenderness up to which the effect does not count.", "1", "r_m"),
            Output("end_ratio", "Ratio of the end moments, negative for double curvature.", "1", "r_e"),
            Output("axial_ratio", "Axial force ratio.", "1", "μ_N"),
        ),
        formulas=(
            "not needed: r_e ≤ 0.9, μ_N = N/(f_c·A) ≤ 0.9 and r_l = l_c/i ≤ r_m = 34 − 12·r_e, r_e = ±M_1/M_2",
            "M = k_M·M_2, k_M = C_m·η_ns ≥ 1.0",
            "C_m = 0.7 + 0.3·r_e ≥ 0.7",
            "η_ns = 1 + 1/(1300·(M_2/N + e_a)/h_0)·(l_c/h)²·ζ_c",
            "ζ_c = 0.5·f_c·A/N ≤ 1.0, e_a = max(20 mm, h/30)",
            "i = h/√12, round: h/4",
        ),
        assumptions=("The section is symmetric in the plane of bending.",),
        limitations=(
            SCOPE,
            "This is the bending between the ends. The sway of the whole storey comes first (R-4102).",
            "Columns of halls with cranes follow Appendix B.0.4 instead.",
            "Walls do not need this step.",
            "The other direction is checked in the same way with its own values.",
        ),
        sources=(gb50010("6.2.3 to 6.2.5", "Limits, magnifier and extra eccentricity."),),
        related=(
            "mechanical/R-4102",
            "mechanical/R-4104",
            "mechanical/R-4105",
        ),
        formula=_formula,
    )
)
