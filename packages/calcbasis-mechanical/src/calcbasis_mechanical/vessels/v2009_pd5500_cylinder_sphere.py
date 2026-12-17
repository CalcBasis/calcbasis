"""mechanical/V-2009 — cylindrical and spherical shells under internal pressure, PD 5500 (3.5.1)."""

from __future__ import annotations

from calcbasis import Calculation, Param, Source, register

from .v2005_div2_cylinder_sphere import (
    SHELL_OUTPUTS,
    design_diameter,
    finish,
    linear_pressure,
    linear_thickness,
    shell_inputs,
)

CALC_ID = "mechanical/V-2009"

SOURCE = Source(
    title="PD 5500 Specification for unfired fusion welded pressure vessels, 3.5.1 (cylindrical and spherical shells)",
    license_status="method_cited",
    note="Cylinder: e = p·D_i/(2·f − p) or p·D_o/(2·f + p). Sphere: e = p·D_i/(4·f − 1.2·p) or p·D_o/(4·f + 0.8·p). PD 5500 has no joint factor in these formulas (the construction category sets the testing instead), so the factor is 1 unless entered. The specification was not read. The two cylinder forms were checked against an Eng-Tips forum thread quoting PD 5500, and the sphere denominator 4·f − 1.2·p against the notes of a public PD 5500 calculator (checalc.com); the outside-diameter sphere form follows by algebra with D_o = D_i + 2·e.",
)

STRESS = Param(
    "allowable_stress",
    "Design strength f at design temperature.",
    unit="MPa",
    symbol="f",
    hard_min=0.0,
    hard_min_exclusive=True,
)
JOINT = Param(
    "joint_efficiency",
    "Joint factor (PD 5500 uses none).",
    unit="1",
    symbol="J",
    default=1.0,
    default_reason="PD 5500 has no joint factor in the shell formulas",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)
SPHERE_A = 1.2


def _formula(v, ctx):
    p = v["design_pressure"]
    f = v["allowable_stress"] * v["joint_efficiency"]
    sphere = v["shape"] == "sphere"
    m, a = (4.0, SPHERE_A) if sphere else (2.0, 1.0)
    inside, d = design_diameter(v, CALC_ID)
    required = linear_thickness(p, f, d, inside, m, a, CALC_ID)
    return finish({}, ctx, v, CALC_ID, required, d, inside, lambda t: linear_pressure(t, f, d, inside, m, a))


register(
    Calculation(
        id=CALC_ID,
        name="Cylindrical and spherical shells under internal pressure (PD 5500)",
        version="1.0.0",
        summary=(
            "Required thickness and maximum pressure of a cylindrical or spherical shell under internal pressure by PD 5500 section 3.5.1, with the design strength f."
        ),
        keywords=(
            "PD 5500 cylinder",
            "PD 5500 3.5.1",
            "design strength f",
            "British pressure vessel code",
            "spherical shell",
            "PD 5500 圆筒",
            "英国规范壁厚",
            "PD 5500 球壳",
        ),
        inputs=shell_inputs(STRESS, JOINT),
        outputs=SHELL_OUTPUTS,
        formulas=(
            "e = p·D_i/(2·f − p) or p·D_o/(2·f + p) for a cylinder",
            "e = p·D_i/(4·f − 1.2·p) or p·D_o/(4·f + 0.8·p) for a sphere",
            "p_max = 2·f·e/(D_i + e) for a cylinder, 4·f·e/(D_i + 1.2·e) for a sphere",
        ),
        assumptions=(
            "Internal pressure only; with the inside diameter given, the corrosion allowance is added to the bore.",
        ),
        limitations=(
            "The design strength f (section 2.3 and Annex K) is not derived here.",
            "Thick-wall limits of the specification are not checked; combined loads and external pressure are separate checks.",
        ),
        sources=(SOURCE,),
        related=("mechanical/V-2002", "mechanical/V-2006", "mechanical/V-2008", "mechanical/V-2005"),
        formula=_formula,
    )
)
