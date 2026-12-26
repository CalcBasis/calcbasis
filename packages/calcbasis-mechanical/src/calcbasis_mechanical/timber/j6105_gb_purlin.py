"""mechanical/J-6105 — timber purlin on a sloping roof (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005

CALC_ID = "mechanical/J-6105"


def _formula(v, ctx):
    width, depth, span = v["width"], v["depth"], v["span"]
    across, along = math.cos(math.radians(v["slope"])), math.sin(math.radians(v["slope"]))
    moment = v["design_load"] * span**2 / 8.0
    strong, weak = moment * across, moment * along
    use = 6e6 * strong / (width * depth**2 * v["bending_strength"])
    use += 6e6 * weak / (depth * width**2 * (v["bending_strength_weak"] or v["bending_strength"]))
    sag = 5.0 * v["characteristic_load"] * (1000.0 * span) ** 4 * 12.0 / (384.0 * v["modulus"] * width * depth)
    sag_strong, sag_weak = sag * across / depth**2, sag * along / width**2
    total, limit = math.hypot(sag_strong, sag_weak), 1000.0 * span / (200.0 if span <= 3.3 else 250.0)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The purlin is not strong enough in bending.")
    if total > limit * (1.0 + 1e-9):
        ctx.warn("too_soft", "The deflection is above its limit.")
    return {
        "utilization": max(use, total / limit),
        "strength_utilization": use,
        "moment_strong": strong,
        "moment_weak": weak,
        "deflection": total,
        "deflection_strong": sag_strong,
        "deflection_weak": sag_weak,
        "limit": limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber purlin on a sloping roof (GB 50005)",
        version="1.0.0",
        summary="Bending about both axes and deflection of a simply supported timber purlin that stands at right angles to a sloping roof.",
        keywords=(
            "purlin",
            "biaxial bending",
            "sloping roof",
            "檩条",
            "双向受弯",
            "斜弯曲",
            "坡屋面",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param("span", "Span of the purlin.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param("slope", "Slope of the roof.", unit="deg", symbol="α", hard_min=0.0, hard_max=60.0),
            Param(
                "design_load",
                "Vertical design load per metre of purlin.",
                unit="kN/m",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "characteristic_load",
                "Vertical load per metre in the characteristic combination.",
                unit="kN/m",
                symbol="q_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Side of the section along the roof.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Side at right angles to the roof.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength about the strong axis, with its adjustments.",
                unit="MPa",
                symbol="f_mx",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength_weak",
                "Design bending strength about the weak axis. Without it the same as for the strong axis.",
                unit="MPa",
                symbol="f_my",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity, with its adjustments.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("strength_utilization", "Utilization in bending.", "1", "U_s"),
            Output("moment_strong", "Moment about the strong axis.", "kN*m", "M_x"),
            Output("moment_weak", "Moment about the weak axis.", "kN*m", "M_y"),
            Output("deflection", "Total deflection.", "mm", "w"),
            Output("deflection_strong", "Deflection at right angles to the roof.", "mm", "w_x"),
            Output("deflection_weak", "Deflection along the roof.", "mm", "w_y"),
            Output("limit", "Limit of the deflection.", "mm", "w_lim"),
        ),
        formulas=(
            "M_x = q·cos α·l²/8, M_y = q·sin α·l²/8",
            "M_x/(W_nx·f_mx) + M_y/(W_ny·f_my) ≤ 1",
            "w = √(w_x² + w_y²) ≤ l/200 up to 3.3 m, l/250 above",
        ),
        assumptions=(
            "The purlin is simply supported in both directions and has no holes.",
            "The load is vertical and passes through the axis of the purlin.",
        ),
        limitations=(
            GB_SCOPE,
            "Take the strength from mechanical/J-5001, J-5004 or J-5005 and adjust it with mechanical/J-5002.",
            "The deck may carry the part of the load along the roof; then set the slope to 0 only if the deck and its nails are designed for it.",
            "Wind suction acts at right angles to the roof and is not vertical; check it on its own.",
        ),
        sources=(gb50005("5.2.10, 5.2.9, 4.3.15", "Equations 5.2.10-1 and 5.2.10-2, limits for purlins."),),
        related=(
            "mechanical/J-6101",
            "mechanical/J-6104",
            "mechanical/J-5001",
        ),
        formula=_formula,
    )
)
