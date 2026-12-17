"""mechanical/V-2008 — cylindrical and spherical shells under internal pressure, AD 2000 Merkblatt B 1."""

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

CALC_ID = "mechanical/V-2008"

SOURCE = Source(
    title="AD 2000-Merkblatt B 1: cylindrical and spherical shells subjected to internal overpressure",
    license_status="method_cited",
    note="With p in bar and K in N/mm²: cylinder s = D_a·p/(20·(K/S)·v + p) + c_1 + c_2; sphere s = D_a·p/(40·(K/S)·v + p) + c_1 + c_2, valid for D_a/D_i not above 1.2. In MPa these are D_a·p/(2·(K/S)·v + p) and D_a·p/(4·(K/S)·v + p); the inside-diameter forms follow from D_a = D_i + 2·s. The Merkblatt was not read. The cylinder formula, the factor 40 for spheres, the D_a/D_i limit of 1.2, S = 1.5 and the weld factors were checked against German public summaries (a vessel manufacturer's Kesselformel page and university Apparatebau lecture notes). An extension of the limit to 1.7 for small pipes is remembered but could not be checked, so it is not applied. The allowable stress entered here is K/S (design strength over safety factor, S = 1.5 for rolled and forged steel at design temperature).",
)

STRESS = Param(
    "allowable_stress",
    "Design strength over safety factor, K/S, at design temperature.",
    unit="MPa",
    symbol="K/S",
    hard_min=0.0,
    hard_min_exclusive=True,
)
JOINT = Param(
    "joint_efficiency",
    "Weld factor v (1.0 or 0.85).",
    unit="1",
    symbol="v",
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
    required = linear_thickness(p, f, d, inside, m, a, CALC_ID)
    outer = d + 2.0 * required if inside else d
    ratio = outer / (outer - 2.0 * required)
    if ratio > 1.2 + 1.0e-12:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: D_a/D_i = {ratio:.3f} is above the B 1 limit of 1.2.",
            hint="Thick-walled cylinders follow AD 2000 B 10.",
        )
    return finish({}, ctx, v, CALC_ID, required, d, inside, lambda t: linear_pressure(t, f, d, inside, m, a))


register(
    Calculation(
        id=CALC_ID,
        name="Cylindrical and spherical shells under internal pressure (AD 2000 B 1)",
        version="1.0.0",
        summary=(
            "Required wall thickness and maximum pressure of a cylindrical or spherical shell under internal pressure by AD 2000-Merkblatt B 1, with the design strength over safety factor K/S and the weld factor v."
        ),
        keywords=(
            "AD 2000 B1",
            "AD-Merkblatt cylinder",
            "design strength K",
            "weld factor v",
            "spherical shell",
            "AD 2000 圆筒",
            "德国规范壁厚",
            "AD 2000 球壳",
        ),
        inputs=shell_inputs(STRESS, JOINT),
        outputs=SHELL_OUTPUTS,
        formulas=(
            "s = D_a·p/(2·(K/S)·v + p) for a cylinder (p in MPa)",
            "s = D_a·p/(4·(K/S)·v + p) for a sphere",
            "p_max = 2·(K/S)·v·s/(D_a − s) for a cylinder, 4·(K/S)·v·s/(D_a − s) for a sphere",
        ),
        assumptions=(
            "Internal pressure only; with the inside diameter given, the corrosion allowance is added to the bore.",
        ),
        limitations=(
            "Valid for D_a/D_i not above 1.2.",
            "The allowances c_1 (under-tolerance) and c_2 (wear) are added outside; here the corrosion allowance stands for c_2.",
        ),
        sources=(SOURCE,),
        related=("mechanical/V-2002", "mechanical/V-2006", "mechanical/V-2009", "mechanical/V-2005"),
        formula=_formula,
    )
)
