"""mechanical/V-2004 — thick cylindrical and spherical shells, ASME VIII-1 Appendix 1-2 and 1-3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v2002_cylinder_thickness import (
    ALLOWABLE,
    ALLOWED_PRESSURE,
    CORROSION,
    INSIDE_DIAMETER,
    JOINT_EFFICIENCY,
    NOMINAL_THICKNESS,
    OUTSIDE_DIAMETER,
    PRESSURE,
    REQUIRED,
    WITH_ALLOWANCE,
    available_thickness,
    note_thickness,
    which_diameter,
)

CALC_ID = "mechanical/V-2004"

SHAPES = ("cylinder", "sphere")

APP1 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, Mandatory Appendix 1-2 (thick "
    "cylindrical shells) and 1-3 (thick spherical shells)",
    license_status="method_cited",
    note="Cylinder, circumferential stress, for t > R/2 or P > 0.385·S·E: t = R·(√Z − 1) with "
    "Z = (S·E + P)/(S·E − P). Cylinder, longitudinal stress, for P > 1.25·S·E: t = R·(√Z − 1) with "
    "Z = P/(S·E) + 1. Sphere, for t > 0.356·R or P > 0.665·S·E: t = R·(Y^(1/3) − 1) with "
    "Y = 2·(S·E + P)/(2·S·E − P). On 2026-12-16 the definitions of Z and Y and the limits were checked "
    "against the sample chapter of Moss, Pressure Vessel Design Manual (Elsevier); the three formulas were "
    "also rederived from the Lamé solution by setting the largest stress equal to S·E. The code text itself "
    "was not read against the current edition.",
    url="https://booksite.elsevier.com/samplechapters/9780750677400/9780750677400.PDF",
)
LAME = Source(
    title="Lamé solution for thick-walled cylinders and spheres under internal pressure (any text on the "
    "theory of elasticity, for example Timoshenko and Goodier)",
    license_status="public_domain",
    note="Cylinder: hoop stress at the bore P·(R_o² + R²)/(R_o² − R²), axial stress P·R²/(R_o² − R²). Sphere: "
    "tangential stress at the bore P·(R_o³ + 2·R³)/(2·(R_o³ − R³)).",
)


def _from_ratio(ratio: float, radius: float, inside: bool) -> float:
    """Thickness from the ratio R_o/R_i and whichever radius is known."""
    return radius * (ratio - 1.0) if inside else radius * (ratio - 1.0) / ratio


def _formula(v, ctx):
    p, c, shape = v["design_pressure"], v["corrosion_allowance"], v["shape"]
    se = v["allowable_stress"] * v["joint_efficiency"]
    e_c = v["circumferential_joint_efficiency"]
    inside, d = which_diameter(v, CALC_ID)
    radius = d / 2.0 + c if inside else d / 2.0
    top = se if shape == "cylinder" else 2.0 * se
    if p >= top:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: P is not below "
            f"{'S·E' if shape == 'cylinder' else '2·S·E'}, where no wall thickness keeps the stress at the "
            "bore within S·E. No result is returned.",
            hint="Check the units of P and S; a higher pressure needs a stronger material or a multilayer or "
            "autofrettaged design outside this code division.",
        )
    out = {}
    if shape == "cylinder":
        factor = (se + p) / (se - p)
        required = _from_ratio(math.sqrt(factor), radius, inside)
        thin = p <= 0.385 * se
        if e_c is not None:
            t_l = _from_ratio(math.sqrt(p / (v["allowable_stress"] * e_c) + 1.0), radius, inside)
            out["longitudinal_stress_thickness"] = t_l
            if t_l > required:
                required = t_l
                ctx.warn(
                    "longitudinal_stress_governs",
                    "The circumferential joints govern: their efficiency is much lower than that of the "
                    "longitudinal joints.",
                )
    else:
        factor = 2.0 * (se + p) / (2.0 * se - p)
        required = _from_ratio(factor ** (1.0 / 3.0), radius, inside)
        thin = p <= 0.665 * se
        if e_c is not None:
            ctx.warn("efficiency_not_used", "circumferential_joint_efficiency applies to a cylinder only.")
    out["shell_factor"] = factor
    if thin:
        ctx.warn(
            "within_thin_shell_range",
            "The pressure is within the range of the thin-shell formula, which is the code formula there "
            "(mechanical/V-2002 for a cylinder, mechanical/V-2003 for a sphere); the two differ slightly.",
        )
    note_thickness(out, ctx, v, required)
    t = available_thickness(v, CALC_ID)
    if t is not None:
        if not inside and t >= radius:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the available thickness is not smaller than the outside radius.",
                hint="Check the nominal thickness and the outside diameter.",
            )
        ratio = (radius + t) / radius if inside else radius / (radius - t)
        if shape == "cylinder":
            z = ratio**2
            p_max = se * (z - 1.0) / (z + 1.0)
            if e_c is not None:
                p_max = min(p_max, v["allowable_stress"] * e_c * (z - 1.0))
        else:
            y = ratio**3
            p_max = 2.0 * se * (y - 1.0) / (y + 2.0)
        out["maximum_allowable_pressure"] = p_max
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thick cylindrical and spherical shells under internal pressure (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Minimum thickness of a thick-walled cylindrical or spherical shell under internal pressure by "
            "ASME VIII-1 Appendix 1-2 and 1-3, for pressures above the range of the thin-shell formulas "
            "(P above 0.385·S·E for a cylinder, 0.665·S·E for a sphere); with a nominal thickness it also "
            "returns the pressure that thickness allows."
        ),
        keywords=(
            "thick shell",
            "thick-walled cylinder",
            "thick sphere",
            "high pressure vessel",
            "Appendix 1-2",
            "ASME VIII-1",
            "Lame",
            "厚壁圆筒",
            "厚壁球壳",
            "高压容器壁厚",
        ),
        inputs=(
            Param("shape", "Shape of the shell.", kind="choice", choices=SHAPES),
            PRESSURE,
            INSIDE_DIAMETER,
            OUTSIDE_DIAMETER,
            ALLOWABLE,
            JOINT_EFFICIENCY,
            CORROSION,
            Param(
                "circumferential_joint_efficiency",
                "Cylinder only: joint efficiency of the circumferential (girth) joints, for the "
                "longitudinal-stress check. Optional.",
                symbol="E_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            NOMINAL_THICKNESS,
        ),
        outputs=(
            REQUIRED,
            WITH_ALLOWANCE,
            ALLOWED_PRESSURE,
            Output("shell_factor", "Factor Z of the cylinder or Y of the sphere.", "1", "Z", intermediate=True),
            Output(
                "longitudinal_stress_thickness",
                "Cylinder: thickness for longitudinal stress, governed by the circumferential joints.",
                "mm",
                "t_l",
                intermediate=True,
            ),
        ),
        formulas=(
            "Z = (S·E + P)/(S·E − P), t = R·(√Z − 1) = R_o·(√Z − 1)/√Z   (cylinder, circumferential stress)",
            "Z = P/(S·E_c) + 1, t_l = R·(√Z − 1)   (cylinder, longitudinal stress)",
            "Y = 2·(S·E + P)/(2·S·E − P), t = R·(Y^(1/3) − 1) = R_o·(Y^(1/3) − 1)/Y^(1/3)   (sphere)",
            "P_max = S·E·(Z − 1)/(Z + 1) with Z = (R_o/R)², or 2·S·E·(Y − 1)/(Y + 2) with Y = (R_o/R)³",
            "t_m = t + c",
        ),
        assumptions=(
            "Internal pressure only, monobloc wall, elastic stress at the bore limited to S·E.",
            "With the inside diameter, R is the inside radius in the corroded condition, D/2 + c.",
        ),
        limitations=(
            "Within the thin-shell range the code formulas are those of mechanical/V-2002 and "
            "mechanical/V-2003; this calculation then only warns.",
            "The code asks for special consideration of vessels above about 20 MPa (3000 psi); layered, "
            "wire-wound and autofrettaged vessels are outside this calculation.",
            "No fatigue, thermal stress or minimum thickness rules.",
        ),
        sources=(APP1, LAME),
        related=("mechanical/V-2002", "mechanical/V-2003", "mechanical/P-209", "mechanical/P-210"),
        formula=_formula,
    )
)
