"""mechanical/J-6202 — timber beam-column (GB 50005)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_E_K, GB_SCOPE, GB_WOOD, gb50005, gb_column_factor

CALC_ID = "mechanical/J-6202"


def _formula(v, ctx):
    width, depth = v["width"], v["depth"]
    offset = 0.05 * depth if v["eccentricity"] is None else v["eccentricity"]
    push = 1000.0 * v["force"] / (width * depth * v["compressive_strength"])
    resistance = width * depth**2 / 6.0 * v["bending_strength"]
    from_offset = 1000.0 * v["force"] * offset / resistance
    bend = 1e6 * v["moment"] / resistance + from_offset
    phi_x = gb_column_factor(CALC_ID, v, 1000.0 * v["effective_length_depth"] * math.sqrt(12.0) / depth)
    phi_y = gb_column_factor(CALC_ID, v, 1000.0 * v["effective_length_width"] * math.sqrt(12.0) / width)
    grow = 1.0 + math.sqrt(push)
    phi_m = max(1.0 - bend / grow, 0.0) ** 2 * max(1.0 - from_offset / grow, 0.0)
    strength = push + bend
    # The moment alone can use up the section; then no axial load is left and the strength check governs.
    stability = push / (phi_x * phi_m) if phi_m > 1e-6 else max(strength, push / (phi_x * 1e-6))
    lateral = push / phi_y + (bend / v["lateral_factor"]) ** 2
    use = max(strength, stability, lateral)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The member is not strong enough.")
    return {
        "utilization": use,
        "strength_utilization": strength,
        "stability_utilization": stability,
        "lateral_utilization": lateral,
        "factor_depth": phi_x,
        "factor_width": phi_y,
        "bending_factor": phi_m,
        "eccentricity_used": offset,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber beam-column (GB 50005)",
        version="1.0.0",
        summary="Strength, buckling in the plane of bending and buckling out of it for a rectangular timber member under compression and bending.",
        keywords=(
            "beam-column",
            "compression and bending",
            "eccentric compression",
            "stud",
            "压弯构件",
            "偏心受压",
            "折减系数",
            "墙骨柱",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            GB_WOOD,
            Param("force", "Design compressive force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "moment",
                "Largest first-order design moment from loads across the member.",
                unit="kN*m",
                symbol="M_0",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "eccentricity",
                "Initial eccentricity of the force. Without it 0.05 times the depth, as the standard allows.",
                unit="mm",
                symbol="e_0",
                required=False,
                hard_min=0.0,
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "depth",
                "Depth of the section in the plane of bending.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_length_depth",
                "Effective length in the plane of bending, from mechanical/J-6003.",
                unit="m",
                symbol="l_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_length_width",
                "Effective length out of the plane of bending.",
                unit="m",
                symbol="l_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength along the grain, with its adjustments.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength, with its adjustments.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lateral_factor",
                "Factor for lateral stability in bending, from mechanical/J-6101.",
                symbol="φ_l",
                required=False,
                default=1.0,
                default_reason="depth up to four times the width",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "compressive_strength_k",
                "Characteristic compressive strength from Annex E. Needed for dimension lumber and glulam.",
                unit="MPa",
                symbol="f_ck",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GB_E_K,
        ),
        outputs=(
            Output("utilization", "Utilization. The member is safe up to 1.", "1", "U"),
            Output("strength_utilization", "Utilization of the section.", "1", "U_s"),
            Output("stability_utilization", "Utilization for buckling in the plane of bending.", "1", "U_b"),
            Output("lateral_utilization", "Utilization for buckling out of the plane.", "1", "U_y"),
            Output("factor_depth", "Stability factor in the plane of bending.", "1", "φ_x"),
            Output("factor_width", "Stability factor out of the plane.", "1", "φ_y"),
            Output("bending_factor", "Reduction for the moment.", "1", "φ_m"),
            Output("eccentricity_used", "Eccentricity that counts.", "mm", "e"),
        ),
        formulas=(
            "N/(A·f_c) + (M_0 + N·e_0)/(W·f_m) ≤ 1",
            "N/(φ_x·φ_m·A) ≤ f_c, φ_m = (1 - k)²·(1 - k_0)",
            "k = (N·e_0 + M_0)/(W·f_m·(1 + √(N/(A·f_c)))), k_0 = N·e_0/(W·f_m·(1 + √(N/(A·f_c))))",
            "N/(φ_y·A·f_c) + ((M_0 + N·e_0)/(φ_l·W·f_m))² ≤ 1",
        ),
        assumptions=(
            "The section is full, without holes or notches.",
            "The moment of the eccentric force is added to the one of the loads in all three checks.",
        ),
        limitations=(
            GB_SCOPE,
            "Take the strength from mechanical/J-5001, J-5004 or J-5005 and adjust it with mechanical/J-5002.",
            "Bending about one axis only. For glulam bent about both axes GB/T 50708 has its own rule.",
            "The utilization for buckling does not grow in step with the load, so do not scale the load with it.",
        ),
        sources=(gb50005("5.3.2, 5.3.3", "Equations 5.3.2-1 to 5.3.2-5 and 5.3.3."),),
        related=(
            "mechanical/J-6002",
            "mechanical/J-6003",
            "mechanical/J-6101",
            "mechanical/J-6201",
        ),
        formula=_formula,
    )
)
