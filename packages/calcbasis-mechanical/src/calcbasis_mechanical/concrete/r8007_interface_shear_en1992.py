"""mechanical/R-8007 — Shear between concrete cast at different times (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
    en_softening,
    en_tension,
)
from ._prestress import signed

CALC_ID = "mechanical/R-8007"

# 6.2.5 (2): c and μ
_FACE = {"very_smooth": (0.025, 0.5), "smooth": (0.20, 0.6), "rough": (0.40, 0.7), "indented": (0.50, 0.9)}


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    grip, rub = _FACE[v["surface"]]
    if v["cohesion"] is not None:
        if v["surface"] != "very_smooth":
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: cohesion can be chosen only for a very smooth surface.",
                hint="Leave it out.",
            )
        grip = v["cohesion"]
    direct, beam = v["joint_stress"], v["shear"]
    if (direct is None) == (beam is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give either joint_stress, or shear with lever_arm.",
            hint="For a beam or slab with a topping use shear and lever_arm.",
        )
    if beam is not None:
        if v["lever_arm"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: shear needs lever_arm.",
                hint="0.9 times the effective depth is a common value.",
            )
        stress = v["force_share"] * beam * 1e3 / (v["lever_arm"] * v["joint_width"])
    else:
        stress = direct
    gamma = v["concrete_factor"]
    press = v["normal_stress"]
    crush = v["long_term_factor"] * f / gamma
    if press < 0.0:
        grip = 0.0
    if v["cracked"] == "yes":
        grip = 0.5 if v["surface"] == "indented" and press >= 0.0 else 0.0
    if v["repeated_loads"] == "yes":
        grip /= 2.0
    counted = min(press, 0.6 * crush)
    ratio = v["steel_area"] / (v["joint_width"] * v["steel_spacing"]) if v["steel_area"] > 0.0 else 0.0
    angle = math.radians(v["steel_angle"])
    bond = grip * en_tension(f, gamma)
    friction = rub * counted
    pin = ratio * fy / 1.15 * (rub * math.sin(angle) + math.cos(angle))
    top = 0.5 * en_softening(f) * crush
    strength = min(bond + friction + pin, top)
    if strength <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the joint has no shear strength under this tension.",
            hint="Add bars across the joint.",
        )
    need = (min(stress, top) - bond - friction) / (fy / 1.15 * (rub * math.sin(angle) + math.cos(angle)))
    result = {
        "joint_shear": stress,
        "joint_strength": strength,
        "utilization": 100.0 * stress / strength,
        "bond_part": bond,
        "friction_part": friction,
        "bar_part": pin,
        "upper_limit": top,
        "needed_steel": max(need, 0.0) * v["joint_width"] * 1e3,
    }
    if stress > top * (1.0 + 1e-9):
        ctx.warn(
            "joint_crushes",
            "The stress is above the upper limit. More bars do not help. Make the joint wider or the concrete stronger.",
        )
    elif stress > strength * (1.0 + 1e-9):
        ctx.warn("joint_too_weak", "The stress is above the strength. Add bars or make the surface rougher.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear between concrete cast at different times (EN 1992-1-1)",
        version="1.0.0",
        summary="Shear stress and strength of the joint between old and new concrete, for four kinds of surface, with bars across the joint, to EN 1992-1-1, 6.2.5.",
        keywords=(
            "interface shear",
            "construction joint",
            "topping",
            "precast",
            "rough surface",
            "shear friction",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "新旧混凝土",
            "叠合面",
            "结合面抗剪",
        ),
        inputs=(
            Param(
                "surface",
                "very_smooth: cast against steel, plastic or planed wood. smooth: slipformed, extruded or left as it was. rough: at least 3 mm deep marks about 40 mm apart. indented: shear keys to Figure 6.9 of the code.",
                kind="choice",
                choices=("very_smooth", "smooth", "rough", "indented"),
            ),
            Param(
                "cohesion",
                "Factor c for a very smooth surface, from 0.025 to 0.10. Left out: 0.025.",
                unit="1",
                symbol="c_v",
                required=False,
                hard_min=0.025,
                hard_max=0.10,
            ),
            CYLINDER,
            SAFETY,
            ALPHA_CC,
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars across the joint.",
                unit="MPa",
                symbol="f_yk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            positive("shear", "Design shear force of the beam or slab.", "kN", "V_Ed", False),
            positive("lever_arm", "Lever arm of the whole section.", "mm", "z", False),
            Param(
                "force_share",
                "Force in the new concrete over the whole pressure or tension force of the section.",
                unit="1",
                symbol="β",
                default=1.0,
                default_reason="the whole force passes the joint",
                hard_min=0.0001,
                hard_max=1.0,
            ),
            positive("joint_stress", "Design shear stress along the joint, in place of shear.", "MPa", "v_i", False),
            positive("joint_width", "Width of the joint.", "mm", "b_i"),
            signed(
                "normal_stress",
                "Lasting stress across the joint that acts together with the shear. Pressure is positive.",
                "MPa",
                "σ_n",
                0.0,
                "no stress",
            ),
            zero(
                "steel_area",
                "Area of the bars that cross the joint in one row and are anchored on both sides.",
                "mm**2",
                "A_s",
                "no bars",
            ),
            Param(
                "steel_spacing",
                "Distance between these rows along the joint.",
                unit="mm",
                symbol="s",
                default=1000.0,
                default_reason="steel_area is given per metre",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_angle",
                "Angle between the bars and the joint.",
                unit="deg",
                symbol="α",
                default=90.0,
                default_reason="bars at right angles",
                hard_min=45.0,
                hard_max=90.0,
            ),
            Param(
                "cracked",
                "yes: the joint can be cracked, for example from bending or shrinkage.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an uncracked joint",
            ),
            Param(
                "repeated_loads",
                "yes: fatigue or dynamic loads. This halves the part of the bond.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="static loads",
            ),
        ),
        outputs=(
            Output("joint_shear", "Design shear stress.", "MPa", "v_Ed"),
            Output("joint_strength", "Design shear strength.", "MPa", "v_Rd"),
            Output("utilization", "Stress over strength.", "percent", "η"),
            Output("needed_steel", "Bars across the joint that the stress needs.", "mm**2/m", "a_s"),
            Output("bond_part", "Part of the bond of the surfaces.", "MPa", "v_1"),
            Output("friction_part", "Part of the stress across the joint.", "MPa", "v_2"),
            Output("bar_part", "Part of the bars.", "MPa", "v_3"),
            Output("upper_limit", "Upper limit of the strength.", "MPa", "v_max"),
        ),
        formulas=(
            "v_Ed = β·V_Ed/(z·b_i), or v_i",
            "v_1 = c·f_ctd, f_ctd = 0.7·f_ctm/γ_c, c = 0.025 (or c_v), 0.20, 0.40, 0.50",
            "v_2 = μ·σ_n, μ = 0.5, 0.6, 0.7, 0.9, σ_n ≤ 0.6·f_cd",
            "v_3 = A_s/(b_i·s)·f_yk/1.15·(μ·sin α + cos α)",
            "v_max = 0.5·ν·f_cd, ν = 0.6·(1 − f_ck/250), f_cd = α_cc·f_ck/γ_c",
            "v_Rd = min(v_1 + v_2 + v_3, v_max)",
            "c = 0 for tension across the joint and for cracked joints; 0.5 for cracked joints with keys; half for repeated loads",
        ),
        assumptions=("The joint is clean and the new concrete is well compacted.",),
        limitations=(
            SCOPE_EN,
            "The strength is that of the weaker concrete. Enter its class.",
            "Sloped bars must lean so that the shear pulls them.",
            "Bars may be stepped along the joint like the shear force. Check each part on its own.",
            "The American rules of ACI 318 use other surfaces and are not included.",
        ),
        sources=(en1992("6.2.5", "Shear at the interface between concrete cast at different times."),),
        related=(
            "mechanical/R-8002",
            "mechanical/R-2509",
            "mechanical/R-8001",
            "mechanical/R-7307",
        ),
        formula=_formula,
    )
)
