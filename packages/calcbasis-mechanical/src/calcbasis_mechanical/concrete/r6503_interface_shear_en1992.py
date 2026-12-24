"""mechanical/R-6503 — Shear between concretes cast at different times (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
    en_tension,
)

CALC_ID = "mechanical/R-6503"
# c and μ of 6.2.5 (2)
SURFACES = {"very_smooth": (0.025, 0.5), "smooth": (0.20, 0.6), "rough": (0.40, 0.7), "indented": (0.50, 0.9)}


def _formula(v, ctx):
    f, fy, width = v["concrete_strength"], v["yield_strength"], v["interface_width"]
    check_range("en1992", f, fy, CALC_ID)
    stress = v["force_share"] * v["shear"] * 1e3 / (v["lever_arm"] * width)
    bond, friction = SURFACES[v["surface"]]
    if v["dynamic"] == "yes":
        bond /= 2.0
    design = v["long_term_factor"] * f / v["concrete_factor"]
    normal = v["normal_stress"]
    if normal < 0.0:
        bond = 0.0
        ctx.warn("tension_across", "Tension across the interface, so the concrete share is zero.")
    elif normal > 0.6 * design:
        normal = 0.6 * design
        ctx.warn("pressure_cut", "The pressure across the interface counts only up to 0.6 times f_cd.")
    angle = math.radians(v["bar_angle"])
    steel = fy / 1.15 * (friction * math.sin(angle) + math.cos(angle))
    concrete = bond * en_tension(f, v["concrete_factor"])
    pressed = friction * normal
    limit = 0.5 * 0.6 * (1.0 - f / 250.0) * design
    lacking = max(stress - concrete - pressed, 0.0) / steel
    result = {
        "shear_stress": stress,
        "concrete_part": concrete,
        "pressure_part": pressed,
        "limit": limit,
        "needed_steel": 1000.0 * width * lacking,
    }
    given = 0.0 if v["steel_area"] is None else v["steel_area"] / (1000.0 * width)
    strength = max(min(concrete + pressed + given * steel, limit), 0.0)
    result.update({"steel_part": given * steel, "strength": strength})
    if strength > 0.0:
        result["utilization"] = 100.0 * stress / strength
    if stress > limit * (1.0 + 1e-9):
        ctx.warn(
            "interface_too_small",
            "The stress is above the limit of the concrete, whatever the steel. Make the interface wider.",
        )
    elif stress > strength * (1.0 + 1e-9):
        ctx.warn("too_weak", "The shear stress is above the strength. Provide needed_steel across the interface.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear between concretes cast at different times (EN 1992-1-1)",
        version="1.0.0",
        summary="Shear stress and strength at the interface of old and new concrete, and the steel across it, to EN 1992-1-1, 6.2.5.",
        keywords=(
            "interface shear",
            "construction joint",
            "precast and topping",
            "composite slab",
            "shear friction",
            "indented joint",
            "EN 1992",
            "Eurocode 2",
            "新旧混凝土界面",
            "叠合面抗剪",
            "施工缝受剪",
        ),
        inputs=(
            positive("shear", "Design shear force of the whole section.", "kN", "V_Ed"),
            positive("lever_arm", "Lever arm of the whole section.", "mm", "z"),
            positive("interface_width", "Width of the interface.", "mm", "b_i"),
            Param(
                "force_share",
                "Force in the new concrete over the whole force in the compression or tension zone.",
                unit="1",
                symbol="β",
                default=1.0,
                default_reason="the whole compression zone lies in the new concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "surface",
                "very_smooth: cast against steel, plastic or planed wood. smooth: slipformed or left free after vibration. rough: at least 3 mm deep roughness about 40 mm apart. indented: keys as in Figure 6.9.",
                kind="choice",
                choices=("very_smooth", "smooth", "rough", "indented"),
            ),
            CYLINDER,
            BAR_STRENGTH,
            positive(
                "steel_area",
                "Bars across the interface with full anchorage on both sides, for each metre of length.",
                "mm**2/m",
                "a_s",
                False,
            ),
            Param(
                "bar_angle",
                "Angle between these bars and the interface, leaning so that shear pulls on them.",
                unit="deg",
                symbol="α",
                default=90.0,
                default_reason="bars at right angles",
                hard_min=45.0,
                hard_max=90.0,
            ),
            Param(
                "normal_stress",
                "Least stress across the interface that acts together with the shear. Positive: pressure, negative: tension.",
                unit="MPa",
                symbol="σ_n",
                default=0.0,
                default_reason="the safe choice where nothing pulls",
            ),
            Param(
                "dynamic",
                "yes: repeated or moving loads, as on bridges. Halves the share of the concrete.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="buildings with still loads",
            ),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output("shear_stress", "Shear stress at the interface.", "MPa", "v_Ed"),
            Output("strength", "Shear strength with the given steel.", "MPa", "v_Rd"),
            Output("utilization", "Stress over strength.", "percent", "η"),
            Output("needed_steel", "Steel across the interface for each metre.", "mm**2/m", "a_n"),
            Output("concrete_part", "Share of the concrete.", "MPa", "v_c"),
            Output("pressure_part", "Share of the pressure across.", "MPa", "v_p"),
            Output("steel_part", "Share of the given steel.", "MPa", "v_s"),
            Output("limit", "Largest strength at all.", "MPa", "v_max"),
        ),
        formulas=(
            "v_Ed = β·V_Ed/(z·b_i)",
            "v_Rd = v_c + v_p + v_s, not above v_max, η = v_Ed/v_Rd",
            "v_c = c·f_ctd, f_ctd = 0.7·f_ctm/γ_c, v_c = 0 for σ_n < 0",
            "v_p = μ·σ_n, σ_n not above 0.6·f_cd",
            "v_s = ρ·f_yd·(μ·sin α + cos α), ρ = a_s/b_i, f_yd = f_yk/1.15",
            "v_max = 0.5·ν·f_cd, ν = 0.6·(1 − f_ck/250), f_cd = α_cc·f_ck/γ_c",
            "c = 0.025, 0.20, 0.40, 0.50 and μ = 0.5, 0.6, 0.7, 0.9 for very smooth, smooth, rough and indented faces",
            "dynamic loads: c/2",
            "a_n = max(v_Ed − v_c − v_p, 0)·b_i/[f_yd·(μ·sin α + cos α)]",
        ),
        assumptions=("Bond, friction and the steel act at the same time.",),
        limitations=(
            SCOPE_EN,
            "Use the weaker of the two concretes.",
            "The steel may follow the shear force in steps along the member.",
            "Joints between slab elements that are not filled fully, or that crack, need the lower values of 6.2.5 (3).",
        ),
        sources=(
            en1992("6.2.5", "Shear at the interface between concretes cast at different times."),
            en1992("6.2.2 (6)", "Factor ν."),
        ),
        related=(
            "mechanical/R-6401",
            "mechanical/R-6301",
        ),
        formula=_formula,
    )
)
