"""mechanical/J-6007 — bearing on timber along, across or at an angle to the grain (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, between, gb50005, missing, scope_error

CALC_ID = "mechanical/J-6007"


_SHORT = ((12.5, 1.75), (25.0, 1.38), (38.0, 1.25), (50.0, 1.19), (75.0, 1.13), (100.0, 1.10), (150.0, 1.00))


def length_factor(length: float) -> float:
    """K_B of Table 5.2.8-1, on a straight line between its entries."""
    if length <= _SHORT[0][0]:
        return _SHORT[0][1]
    for (x0, y0), (x1, y1) in zip(_SHORT, _SHORT[1:], strict=False):
        if length <= x1:
            return y0 + (y1 - y0) * (length - x0) / (x1 - x0)
    return 1.0


def _formula(v, ctx):
    angle, across, along = v["angle"], v["bearing_strength"], v["compressive_strength"]
    if (angle > 10.0 and across is None) or (angle < 90.0 and along is None):
        raise missing(CALC_ID, "a strength for this angle is missing.", "Give both strengths for a force at an angle.")
    if angle <= 10.0:
        strength = along
    elif angle == 90.0:
        strength = across
    else:
        if across > along:
            raise scope_error(CALC_ID, "the strength across the grain is above the one along it.", "Swap the two.")
        strength = along / (1.0 + (along / across - 1.0) * (angle - 10.0) / 80.0 * math.sin(math.radians(angle)))
    k_length = k_size = 1.0
    if v["use_factors"] == "yes":
        if angle != 90.0:
            raise scope_error(CALC_ID, "the factors are for a force across the grain.", "Leave use_factors at no.")
        if v["high_bending"] == "no":
            k_length = length_factor(v["contact_length"])
        k_size = between(1.0, 1.15, min(max(v["section_ratio"] - 1.0, 0.0), 1.0))
    area = v["contact_width"] * v["contact_length"]
    capacity = strength * k_length * k_size * area / 1000.0
    use = v["force"] / capacity
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The bearing pressure is above the design strength.")
    return {
        "utilization": use,
        "stress": 1000.0 * v["force"] / area,
        "strength": strength,
        "length_factor": k_length,
        "size_factor": k_size,
        "capacity": capacity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing on timber along, across or at an angle to the grain (GB 50005)",
        version="1.0.0",
        summary="Bearing pressure of a support, washer or notch on timber, with the length and size factors for dimension lumber.",
        keywords=(
            "bearing",
            "compression perpendicular to grain",
            "support",
            "washer",
            "局部承压",
            "横纹承压",
            "支座承压",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "force",
                "Design force on the contact area.",
                unit="kN",
                symbol="N_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "contact_width",
                "Width of the contact area across the grain.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "contact_length",
                "Length of the contact area along the grain.",
                unit="mm",
                symbol="l_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle",
                "Angle between the force and the grain: 90 across, as at the support of a beam; 0 along.",
                unit="deg",
                symbol="α",
                required=False,
                default=90.0,
                default_reason="a support or load on a beam",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "bearing_strength",
                "Design bearing strength across the grain: the value for a part of the face if the contact is up to 150 mm long and at least 75 mm from the end, else the value for the whole face. Needed above 10°.",
                unit="MPa",
                symbol="f_c,90",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength along the grain. Needed below 90°.",
                unit="MPa",
                symbol="f_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "use_factors",
                "yes: a beam of visually or machine graded dimension lumber, with the contact at least 75 mm from the end. It brings the factors for a short contact and a flat section.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="no gain",
            ),
            Param(
                "high_bending",
                "yes: the bending stress is high at the contact, so a short contact brings nothing.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a support",
            ),
            Param(
                "section_ratio",
                "Width of the member over its depth, for the size factor.",
                symbol="r",
                required=False,
                default=1.0,
                default_reason="a section on edge",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("stress", "Bearing pressure.", "MPa", "σ_c"),
            Output("strength", "Strength it is held against, without the factors.", "MPa", "f_cα"),
            Output("length_factor", "Factor for a short contact.", "1", "K_B"),
            Output("size_factor", "Factor for a flat section.", "1", "K_Zcp"),
            Output("capacity", "Largest design force.", "kN", "N_u"),
        ),
        formulas=(
            "N_c/(b·l_b·K_B·K_Zcp) ≤ f_c,90 (across the grain)",
            "N_c/(b·l_b) ≤ f_cα (at an angle)",
            "f_cα = f_c/(1 + (f_c/f_c,90 - 1)·(α - 10°)/80°·sin α), f_c up to 10°",
            "K_B from Table 5.2.8-1, K_Zcp = 1 + 0.15·(r - 1), 1 to 1.15",
        ),
        assumptions=("The pressure is even over the contact area.",),
        limitations=(
            GB_SCOPE,
            "Take the strength from mechanical/J-5001, J-5004 or J-5005 and adjust it with mechanical/J-5002.",
            "The commentary keeps the factors for a short contact and a flat section to graded dimension lumber.",
            "For washers of tension bolts take the strength below washers, except at the end of a member.",
        ),
        sources=(
            gb50005("5.2.8, 4.3.3, Tables 5.2.8-1 and 5.2.8-2", "Equations 5.2.8 and 4.3.3-2 and the two factors."),
        ),
        related=(
            "mechanical/J-5001",
            "mechanical/J-5003",
            "mechanical/J-6102",
            "mechanical/J-6101",
        ),
        formula=_formula,
    )
)
