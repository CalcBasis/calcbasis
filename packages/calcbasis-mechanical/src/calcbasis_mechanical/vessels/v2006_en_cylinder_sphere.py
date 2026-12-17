"""mechanical/V-2006 — cylindrical and spherical shells under internal pressure, EN 13445-3 (7.4.2, 7.4.3)."""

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

CALC_ID = "mechanical/V-2006"

SOURCE = Source(
    title="EN 13445-3 Unfired pressure vessels, Part 3: Design, clauses 7.4.2 (cylindrical shells) and 7.4.3 (spherical shells)",
    license_status="method_cited",
    note="Cylinder: e = P·D_i/(2·f·z − P) or P·D_e/(2·f·z + P), P_max = 2·f·z·e_a/D_m. Sphere: e = P·D_i/(4·f·z − P) or P·D_e/(4·f·z + P), P_max = 4·f·z·e_a/D_m. Valid for e/D_e not above 0.16. The standard was not read. Equations 7.4-1 to 7.4-6 and the 0.16 limit were checked against a public calculation worksheet for EN 13445-3 clause 7.4 from a CERN engineering course (indico.cern.ch event 633791), whose worked numbers are reproduced in the verification cases.",
)

STRESS = Param(
    "allowable_stress",
    "Nominal design stress f at design temperature.",
    unit="MPa",
    symbol="f",
    hard_min=0.0,
    hard_min_exclusive=True,
)
JOINT = Param(
    "joint_efficiency",
    "Joint coefficient z (1, 0.85 or 0.7 by testing group).",
    unit="1",
    symbol="z",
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
    if required / outer > 0.16 + 1.0e-12:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: e/D_e = {required / outer:.3f} is above 0.16, the limit of clause 7.4.",
            hint="Thick shells need design by analysis or another code's thick-wall rules.",
        )
    return finish({}, ctx, v, CALC_ID, required, d, inside, lambda t: linear_pressure(t, f, d, inside, m, a))


register(
    Calculation(
        id=CALC_ID,
        name="Cylindrical and spherical shells under internal pressure (EN 13445-3)",
        version="1.0.0",
        summary=(
            "Required thickness and maximum pressure of a cylindrical or spherical shell under internal pressure by EN 13445-3 clauses 7.4.2 and 7.4.3, with the nominal design stress and the joint coefficient."
        ),
        keywords=(
            "EN 13445 cylinder",
            "EN 13445-3 7.4.2",
            "nominal design stress",
            "joint coefficient",
            "spherical shell",
            "欧标圆筒",
            "欧标球壳",
            "EN 13445 壁厚",
        ),
        inputs=shell_inputs(STRESS, JOINT),
        outputs=SHELL_OUTPUTS,
        formulas=(
            "e = P·D_i/(2·f·z − P) or P·D_e/(2·f·z + P) for a cylinder",
            "e = P·D_i/(4·f·z − P) or P·D_e/(4·f·z + P) for a sphere",
            "P_max = 2·f·z·e_a/D_m for a cylinder, 4·f·z·e_a/D_m for a sphere",
        ),
        assumptions=(
            "Internal pressure only; with the inside diameter given, the corrosion allowance is added to the bore.",
        ),
        limitations=(
            "Valid for e/D_e not above 0.16.",
            "The nominal design stress f (clause 6) and the test and exceptional load cases are not derived here.",
        ),
        sources=(SOURCE,),
        related=("mechanical/V-2002", "mechanical/V-2005", "mechanical/V-1304", "mechanical/V-2007"),
        formula=_formula,
    )
)
