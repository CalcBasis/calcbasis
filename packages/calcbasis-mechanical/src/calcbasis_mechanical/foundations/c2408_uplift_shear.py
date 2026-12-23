"""mechanical/C-2408 — Uplift of a footing: shear method (GB 50135)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50135, not_negative, positive, zero
from .c2407_uplift_soil_weight import horizontal_factor

CALC_ID = "mechanical/C-2408"

# Critical depth over width (lower end of the range in Table 7.4.5) and largest depth over width.
SOILS = {
    "rock_gravel_coarse_sand": (3.0, 4.0),
    "fine_sand": (2.5, 4.0),
    "firm_clay": (2.5, 3.5),
    "soft_clay": (1.5, 3.5),
}


def _formula(v, ctx):
    pull, d, depth, c = v["uplift"], v["base_diameter"], v["uplift_depth"], v["cohesion"]
    ratio, limit = SOILS[v["soil"]]
    if v["critical_ratio"] is not None:
        ratio = v["critical_ratio"]
    if depth > limit * d * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the depth is {depth / d:.3g} times the width; the formula holds up to {limit:g}.",
            hint="Make the base wider, or treat it as a pile.",
        )
    critical = ratio * d
    footing = v["footing_weight"] / v["footing_safety"]
    if v["method"] == "soft_plastic_clay":
        if c <= 0.0:
            raise CalcError("missing_input", f"{CALC_ID}: soft plastic clay needs its cohesion.", hint="Give cohesion.")
        shear, soil, factor = 8.0 * d**2 * c, 0.0, 1.0
    else:
        if v["factor_1"] is None or v["factor_2"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: factor_1 and factor_2 are needed for depth/width = {depth / d:.3g}.",
                hint="Read A_1 and A_2 for the friction angle from Figures J.0.4-1 to J.0.4-3 of GB 50135.",
            )
        used = min(depth, critical)
        factor = horizontal_factor(v["horizontal_force"] / pull) * (1.2 if v["slab_angle"] > 45.0 else 1.0)
        shear = factor * (0.4 * v["factor_1"] * c * used**2 + 0.8 * v["factor_2"] * v["soil_unit_weight"] * used**3)
        column = math.pi / 4.0 * d**2 * (depth - used)
        if v["lower_footing_volume"] > column:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: lower_footing_volume is larger than the soil column of {column:.4g} m³.",
                hint="Count only the concrete between the critical depth and uplift_depth.",
            )
        soil = v["soil_unit_weight"] * (column - v["lower_footing_volume"])
    capacity = (shear + soil) / v["soil_safety"] + footing
    use = pull / capacity
    if use > 1.0 + 1e-9:
        ctx.warn("uplift", f"The uplift of {pull:.4g} kN is larger than the allowed {capacity:.4g} kN.")
    return {
        "capacity": capacity,
        "utilization": use,
        "shear_resistance": shear,
        "soil_weight": soil,
        "critical_depth": critical,
        "depth_ratio": depth / d,
        "reduction": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Uplift of a footing: shear method (GB 50135)",
        version="1.0.0",
        summary="Allowed uplift force of a round footing in undisturbed soil from the shear strength on the slip surface and the weight of the footing, to GB 50135-2019, 7.4.5 and Appendix J.",
        keywords=(
            "footing uplift",
            "uplift capacity",
            "shear method",
            "undisturbed soil",
            "pull-out",
            "抗拔",
            "剪切法",
            "原状土",
            "GB 50135",
        ),
        inputs=(
            positive("uplift", "Uplift force on the footing, without partial factors.", "kN", "F"),
            positive("base_diameter", "Diameter of the base.", "m", "d"),
            positive("uplift_depth", "Depth from ground level to the top edge of the slab rim.", "m", "h_t"),
            Param(
                "soil",
                "Undisturbed soil. firm_clay: hard to plastic, medium to dense; soft_clay: plastic to soft. Silt counts as clay.",
                kind="choice",
                choices=tuple(SOILS),
            ),
            not_negative("cohesion", "Cohesion of the saturated soil.", "kPa", "c"),
            positive("soil_unit_weight", "Unit weight of the soil; less buoyancy below water.", "kN/m**3", "γ_t"),
            not_negative("footing_weight", "Weight of the footing, less buoyancy.", "kN", "G_f"),
            Param(
                "method",
                "general: slip surface with cohesion and friction. soft_plastic_clay: the rule for a base in soft plastic clay.",
                kind="choice",
                choices=("general", "soft_plastic_clay"),
                default="general",
                default_reason="the rule for all other soils",
            ),
            not_negative(
                "factor_1",
                "Factor for the cohesion, from Figure J.0.4-1 for friction angle and h_t/d.",
                "1",
                "A_1",
                False,
            ),
            not_negative("factor_2", "Factor for the friction, from Figures J.0.4-2 and J.0.4-3.", "1", "A_2", False),
            positive(
                "critical_ratio",
                "Critical depth over diameter, in place of the lower end of the range in Table 7.4.5.",
                "1",
                "k_cr",
                False,
                hard_max=4.0,
            ),
            zero(
                "horizontal_force",
                "Horizontal force that acts together with the uplift.",
                "kN",
                "P_h",
                "no horizontal force",
            ),
            Param(
                "slab_angle",
                "Angle between the vertical and the sloping top of the slab; above 45° the shear counts 1.2 times.",
                unit="deg",
                symbol="α",
                default=45.0,
                default_reason="no increase, on the safe side",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            zero(
                "lower_footing_volume",
                "Volume of the concrete between the critical depth and uplift_depth.",
                "m**3",
                "ΔV_0",
                "base above the critical depth, or a thin pedestal",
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
            Output("shear_resistance", "Shear on the slip surface, vertical part.", "kN", "V_e"),
            Output("soil_weight", "Weight of the soil column below the critical depth.", "kN", "G_e"),
            Output("critical_depth", "Depth over which the slip surface forms.", "m", "h_cr"),
            Output("depth_ratio", "Depth over diameter, for reading the figures.", "1", "h_t/d"),
            Output("reduction", "Factor for the horizontal force and the slab angle.", "1", "ψ"),
        ),
        formulas=(
            "h_cr = k_cr·d, h_1 = min(h_t, h_cr)",
            "V_e = ψ·(0.4·A_1·c·h_1² + 0.8·A_2·γ_t·h_1³)",
            "G_e = γ_t·[π/4·d²·(h_t − h_1) − ΔV_0]",
            "F_a = (V_e + G_e)/γ_R1 + G_f/γ_R2, η = F/F_a",
            "soft plastic clay: V_e = 8·d²·c, G_e = 0",
        ),
        assumptions=(
            "The soil above the base was not dug away. For backfill use mechanical/C-2407.",
            "The horizontal force lowers V_e only; ψ includes 1.2 for α > 45°.",
        ),
        limitations=(
            SCOPE,
            "A_1 and A_2 stand in curves of the code and have to be read there.",
            "The bars at the top of the slab follow from mechanical/C-4109.",
        ),
        sources=(
            gb50135(
                "7.4.5, Table 7.4.5 and Appendix J.0.4",
                "Shear on the slip surface, critical depths and safety factors.",
            ),
        ),
        related=(
            "mechanical/C-2407",
            "mechanical/C-4109",
        ),
        formula=_formula,
    )
)
