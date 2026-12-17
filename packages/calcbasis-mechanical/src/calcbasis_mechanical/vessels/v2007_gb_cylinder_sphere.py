"""mechanical/V-2007 — cylindrical and spherical shells under internal pressure, GB/T 150.3-2024 chapter 5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Param, Source, register

from .v2005_div2_cylinder_sphere import (
    SHELL_OUTPUTS,
    design_diameter,
    finish,
    linear_pressure,
    linear_thickness,
    shell_inputs,
)

CALC_ID = "mechanical/V-2007"

SOURCE = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, chapter 5 (cylindrical and spherical shells under internal pressure; chapter 3 of the 2011 edition)",
    license_status="method_cited",
    note="Cylinder: δ = p_c·D_i/(2·[σ]^t·φ − p_c) or p_c·D_o/(2·[σ]^t·φ + p_c), valid for p_c not above 0.4·[σ]^t·φ; stress check σ^t = p_c·(D_i + δ_e)/(2·δ_e) ≤ [σ]^t·φ, [p_w] = 2·δ_e·[σ]^t·φ/(D_i + δ_e). Sphere: δ = p_c·D_i/(4·[σ]^t·φ − p_c) or p_c·D_o/(4·[σ]^t·φ + p_c), valid for p_c not above 0.6·[σ]^t·φ; [p_w] = 4·δ_e·[σ]^t·φ/(D_i + δ_e). Checked on 2026-12-17 against the 2024 edition, where this is chapter 5 (clauses 5.3 and 5.4, formulas (5-1) to (5-15)): the thickness formulas on inside and outside diameter, the stress checks and [p_w] all agree. The 2024 edition gives the ranges as K = D_o/D_i ≤ 1.5 or p_c ≤ 0.4·[σ]^t·φ for cylinders and K ≤ 1.35 or p_c ≤ 0.6·[σ]^t·φ for spheres. The 2011 edition (chapter 3) was not read.",
)

STRESS = Param(
    "allowable_stress",
    "Allowable stress [σ]^t at design temperature.",
    unit="MPa",
    symbol="[σ]^t",
    hard_min=0.0,
    hard_min_exclusive=True,
)
JOINT = Param(
    "joint_efficiency",
    "Welded joint coefficient φ.",
    unit="1",
    symbol="φ",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)
SPHERE_A = 1.0


def _formula(v, ctx):
    p = v["design_pressure"]
    f = v["allowable_stress"] * v["joint_efficiency"]
    sphere = v["shape"] == "sphere"
    m, a = (4.0, SPHERE_A) if sphere else (2.0, 1.0)
    inside, d = design_diameter(v, CALC_ID)
    limit = (0.6 if sphere else 0.4) * f
    if p > limit * (1.0 + 1.0e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: p_c is above {0.6 if sphere else 0.4}·[σ]^t·φ = {limit:.2f} MPa, the limit of the formula.",
            hint="Thick-walled shells are outside this chapter; check the units of pressure and stress.",
        )
    required = linear_thickness(p, f, d, inside, m, a, CALC_ID)
    return finish({}, ctx, v, CALC_ID, required, d, inside, lambda t: linear_pressure(t, f, d, inside, m, a))


register(
    Calculation(
        id=CALC_ID,
        name="Cylindrical and spherical shells under internal pressure (GB/T 150.3)",
        version="1.0.1",
        summary=(
            "Calculated thickness and maximum allowable working pressure of a cylindrical or spherical shell under internal pressure by GB/T 150.3-2024 chapter 5; the pressure ratio equals the calculated stress over the allowable stress times the joint coefficient."
        ),
        keywords=(
            "GB 150 cylinder",
            "GB/T 150.3",
            "calculated thickness",
            "welded joint coefficient",
            "spherical shell",
            "国标圆筒",
            "内压圆筒计算厚度",
            "国标球壳",
            "最大允许工作压力",
        ),
        inputs=shell_inputs(STRESS, JOINT),
        outputs=SHELL_OUTPUTS,
        formulas=(
            "δ = p_c·D_i/(2·[σ]^t·φ − p_c) or p_c·D_o/(2·[σ]^t·φ + p_c) for a cylinder",
            "δ = p_c·D_i/(4·[σ]^t·φ − p_c) or p_c·D_o/(4·[σ]^t·φ + p_c) for a sphere",
            "[p_w] = 2·δ_e·[σ]^t·φ/(D_i + δ_e) for a cylinder, 4·δ_e·[σ]^t·φ/(D_i + δ_e) for a sphere",
        ),
        assumptions=(
            "Internal pressure only; with the inside diameter given, the corrosion allowance is added to the bore.",
        ),
        limitations=(
            "Valid for p_c not above 0.4·[σ]^t·φ (cylinder) or 0.6·[σ]^t·φ (sphere).",
            "The plate under-tolerance and the minimum thickness of GB/T 150.1 (V-1004, V-1003) are applied separately.",
        ),
        sources=(SOURCE,),
        related=("mechanical/V-2002", "mechanical/V-1003", "mechanical/V-1305", "mechanical/V-1111"),
        formula=_formula,
    )
)
