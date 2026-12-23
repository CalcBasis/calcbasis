"""mechanical/C-2407 — Uplift of a footing: soil weight method (GB 50135)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50135, not_negative, positive, zero

CALC_ID = "mechanical/C-2407"

# Soil: unit weight, angle, critical depth over width for round and square bases, largest depth over width for both.
SOILS = {
    "hard_clay": (17.0, 25.0, 2.0, 2.5, 3.5, 4.5),
    "plastic_clay": (16.0, 20.0, 1.5, 2.0, 3.5, 4.5),
    "soft_clay": (15.0, 0.0, 1.2, 1.5, 3.5, 4.5),
    "coarse_sand_gravel": (17.0, 28.0, 2.5, 3.0, 4.0, 5.0),
    "fine_sand": (16.0, 26.0, 2.5, 3.0, 4.0, 5.0),
    "silty_sand": (15.0, 22.0, 2.5, 3.0, 4.0, 5.0),
    "loose": (15.0, 0.0, 2.5, 3.0, 4.0, 5.0),
}


def horizontal_factor(ratio: float) -> float:
    """Reduction for a horizontal force beside the uplift (Appendix J.0.1), linear within each range."""
    points = ((0.15, 1.0), (0.4, 0.9), (0.7, 0.8), (1.0, 0.75))
    if ratio <= points[0][0]:
        return 1.0
    for (xa, ya), (xb, yb) in zip(points, points[1:], strict=False):
        if ratio <= xb * (1.0 + 1e-12):
            return ya + (yb - ya) * (ratio - xa) / (xb - xa)
    raise CalcError(
        "out_of_scope",
        f"The horizontal force is {ratio:.3g} times the uplift; the code covers up to 1.",
        hint="Use a deeper footing with ties, or piles, for such a force.",
    )


def _formula(v, ctx):
    pull, b, depth = v["uplift"], v["base_width"], v["uplift_depth"]
    round_base = v["shape"] == "round"
    unit_weight, angle, round_critical, square_critical, round_limit, square_limit = SOILS[v["soil"]]
    if v["soil_unit_weight"] is not None:
        unit_weight = v["soil_unit_weight"]
    if v["soil_angle"] is not None:
        angle = v["soil_angle"]
    limit = round_limit if round_base else square_limit
    if depth > limit * b * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the depth is {depth / b:.3g} times the width; the formula holds up to {limit:g}.",
            hint="Make the base wider, or treat it as a pile.",
        )
    critical = (round_critical if round_base else square_critical) * b
    cone = min(depth, critical)
    spread = cone * math.tan(math.radians(angle))
    shape = math.pi / 4.0 if round_base else 1.0
    volume = shape * (cone * (b**2 + 2.0 * b * spread + 4.0 / 3.0 * spread**2) + b**2 * (depth - cone))
    if v["footing_volume"] >= volume:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the footing is larger than the soil body of {volume:.4g} m³.",
            hint="footing_volume counts only the concrete within uplift_depth.",
        )
    factor = horizontal_factor(v["horizontal_force"] / pull)
    if v["slab_angle"] < 45.0:
        factor *= 0.8
    soil = unit_weight * (volume - v["footing_volume"]) * factor
    capacity = soil / v["soil_safety"] + v["footing_weight"] / v["footing_safety"]
    use = pull / capacity
    if use > 1.0 + 1e-9:
        ctx.warn("uplift", f"The uplift of {pull:.4g} kN is larger than the allowed {capacity:.4g} kN.")
    return {
        "capacity": capacity,
        "utilization": use,
        "soil_weight": soil,
        "soil_volume": volume,
        "critical_depth": critical,
        "top_width": b + 2.0 * spread,
        "reduction": factor,
        "used_angle": angle,
        "used_unit_weight": unit_weight,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Uplift of a footing: soil weight method (GB 50135)",
        version="1.0.0",
        summary="Allowed uplift force of a square or round footing in backfill from the weight of the soil body above it and of the footing, to GB 50135-2019, 7.4.3 and Appendix J.",
        keywords=(
            "footing uplift",
            "uplift capacity",
            "soil cone",
            "tower foundation",
            "pull-out",
            "抗拔",
            "土重法",
            "上拔",
            "铁塔基础",
            "GB 50135",
        ),
        inputs=(
            positive("uplift", "Uplift force on the footing, without partial factors.", "kN", "F"),
            Param(
                "shape",
                "Shape of the base.",
                kind="choice",
                choices=("square", "round"),
                default="square",
                default_reason="the usual shape below lattice towers",
            ),
            positive("base_width", "Side of the square base, or diameter of the round base.", "m", "b"),
            positive("uplift_depth", "Depth from ground level to the top edge of the slab rim.", "m", "h_t"),
            Param(
                "soil",
                "Backfill. hard_clay: hard, dense; plastic_clay: medium dense; soft_clay: soft, slightly dense; loose: loose sand or gravel. Silt counts as clay.",
                kind="choice",
                choices=tuple(SOILS),
            ),
            not_negative("footing_volume", "Volume of the concrete within uplift_depth.", "m**3", "V_0"),
            not_negative("footing_weight", "Weight of the whole footing, less buoyancy.", "kN", "G_f"),
            zero(
                "horizontal_force",
                "Horizontal force that acts together with the uplift.",
                "kN",
                "P_h",
                "no horizontal force",
            ),
            Param(
                "slab_angle",
                "Angle between the vertical and the sloping top of the slab; 90° for a flat slab.",
                unit="deg",
                symbol="α",
                default=90.0,
                default_reason="flat slab",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            positive(
                "soil_unit_weight",
                "Unit weight of the backfill, in place of the table; less buoyancy below water.",
                "kN/m**3",
                "γ_0",
                False,
            ),
            Param(
                "soil_angle",
                "Uplift angle of the soil body, in place of the table; 0 for backfill of unknown quality.",
                unit="deg",
                symbol="α_0",
                required=False,
                hard_min=0.0,
                hard_max=30.0,
            ),
            positive(
                "soil_safety",
                "Safety factor for the soil.",
                "1",
                "γ_R1",
                False,
                default=2.0,
                default_reason="GB 50135-2019, 7.4.3",
            ),
            positive(
                "footing_safety",
                "Safety factor for the weight of the footing.",
                "1",
                "γ_R2",
                False,
                default=1.4,
                default_reason="GB 50135-2019, 7.4.3",
            ),
        ),
        outputs=(
            Output("capacity", "Allowed uplift force.", "kN", "F_a"),
            Output("utilization", "Uplift over allowed uplift.", "1", "η"),
            Output("soil_weight", "Weight of the soil body that counts.", "kN", "G_e"),
            Output("soil_volume", "Volume of the soil body with the footing in it.", "m**3", "V_t"),
            Output("critical_depth", "Depth over which the soil body spreads.", "m", "h_cr"),
            Output("top_width", "Width of the soil body at its top.", "m", "b_t"),
            Output("reduction", "Factor for the horizontal force and the slab angle.", "1", "ψ"),
            Output("used_angle", "Uplift angle that was used.", "deg", "α_u"),
            Output("used_unit_weight", "Unit weight of the soil that was used.", "kN/m**3", "γ_u"),
        ),
        formulas=(
            "h_1 = min(h_t, h_cr), h_cr = 1.2·b to 3.0·b by soil and shape",
            "square: V_t = h_1·(b² + 2·b·h_1·tan α_u + 4/3·h_1²·tan² α_u) + b²·(h_t − h_1)",
            "round: V_t = π/4 times the same expression",
            "G_e = ψ·γ_u·(V_t − V_0)",
            "F_a = G_e/γ_R1 + G_f/γ_R2, η = F/F_a",
            "ψ from 1.0 at P_h/F = 0.15 to 0.75 at P_h/F = 1, times 0.8 for α < 45°",
            "b_t = b + 2·h_1·tan α_u",
        ),
        assumptions=(
            "The footing stands in backfill that reaches at least the density of the table.",
            "For soft clay the table gives 10° to 0°; 0° is used unless soil_angle is given.",
            "For a rectangle with sides up to 3 to 1, use a round base with d = 0.6·(b + l).",
        ),
        limitations=(
            SCOPE,
            "In the printed formula for a round base below the critical depth the factor π/4 is missing before d²·(h_t − h_cr); it is used here.",
            "The bars at the top of the slab follow from mechanical/C-4109.",
        ),
        sources=(
            gb50135(
                "7.4.3, Tables 7.4.3-1 and 7.4.3-2, and Appendix J.0.1",
                "Soil body, angles, critical depths and safety factors.",
            ),
        ),
        related=(
            "mechanical/C-2408",
            "mechanical/C-4109",
            "mechanical/C-1006",
        ),
        formula=_formula,
    )
)
