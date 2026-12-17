"""mechanical/V-2003 — spherical shell under internal pressure, ASME VIII-1 UG-27(d) and Appendix 1-1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Source, register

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

CALC_ID = "mechanical/V-2003"

UG27D = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-27(d) (spherical shells) and "
    "Mandatory Appendix 1-1",
    license_status="method_cited",
    note="t = P·R/(2·S·E − 0.2·P), valid for t ≤ 0.356·R or P ≤ 0.665·S·E. On 2026-12-16 the formula was "
    "checked against a university summary of the code rules (University of Washington ME 356, Table 9.3) and "
    "the two limits against the sample chapter of Moss, Pressure Vessel Design Manual (Elsevier). The "
    "outside-radius form t = P·R_o/(2·S·E + 0.8·P) follows from R = R_o − t by algebra. The code text itself "
    "was not read against the current edition.",
    url="https://faculty.washington.edu/vkumar/me356/pv_rules.pdf",
)


def sphere_thickness(p: float, se: float, radius: float, inside: bool) -> float:
    return p * radius / (2.0 * se - 0.2 * p) if inside else p * radius / (2.0 * se + 0.8 * p)


def sphere_pressure(se: float, t: float, radius: float, inside: bool) -> float:
    return 2.0 * se * t / (radius + 0.2 * t) if inside else 2.0 * se * t / (radius - 0.8 * t)


def evaluate(v, ctx, calc_id: str) -> dict:
    """Shared by the spherical shell and the hemispherical head (mechanical/V-2103)."""
    p, c = v["design_pressure"], v["corrosion_allowance"]
    se = v["allowable_stress"] * v["joint_efficiency"]
    inside, d = which_diameter(v, calc_id)
    radius = d / 2.0 + c if inside else d / 2.0
    if p > 0.665 * se:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: P is above 0.665·S·E, where the wall is thicker than "
            "0.356 times the inside radius and the thin-shell formula no longer holds. No result is returned.",
            hint="Use mechanical/V-2004 (thick shells, Appendix 1-3), and check the units of P and S.",
        )
    out = {"design_radius": radius}
    note_thickness(out, ctx, v, sphere_thickness(p, se, radius, inside))
    t = available_thickness(v, calc_id)
    if t is not None:
        # t ≤ 0.356·R_i; with the outside radius R_i = R_o − t.
        if t > (0.356 * radius if inside else 0.356 / 1.356 * radius):
            ctx.warn(
                "thick_wall",
                "The available thickness is more than 0.356 times the inside radius; the allowable pressure is "
                "not returned. Use mechanical/V-2004.",
            )
        else:
            out["maximum_allowable_pressure"] = sphere_pressure(se, t, radius, inside)
    return out


RADIUS = Output(
    "design_radius",
    "Radius used: the corroded inside radius D/2 + c, or the outside radius.",
    "mm",
    "R",
    intermediate=True,
)
INPUTS = (PRESSURE, INSIDE_DIAMETER, OUTSIDE_DIAMETER, ALLOWABLE, JOINT_EFFICIENCY, CORROSION, NOMINAL_THICKNESS)
OUTPUTS = (REQUIRED, WITH_ALLOWANCE, ALLOWED_PRESSURE, RADIUS)
FORMULAS = (
    "t = P·R/(2·S·E − 0.2·P), or with the outside radius t = P·R_o/(2·S·E + 0.8·P)",
    "t_m = t + c",
    "P_max = 2·S·E·t/(R + 0.2·t), with t = t_n − c",
)

register(
    Calculation(
        id=CALC_ID,
        name="Spherical shell thickness under internal pressure (ASME VIII-1)",
        version="1.0.0",
        summary=(
            "Minimum thickness of a spherical pressure vessel shell under internal pressure by ASME VIII-1 "
            "UG-27(d), on the inside or the outside diameter; with a nominal thickness it also returns the "
            "pressure that thickness allows."
        ),
        keywords=(
            "spherical shell thickness",
            "sphere pressure vessel",
            "spherical tank",
            "UG-27",
            "ASME VIII-1",
            "球壳厚度",
            "球形容器",
            "球罐壁厚",
            "内压球壳",
        ),
        inputs=INPUTS,
        outputs=OUTPUTS,
        formulas=FORMULAS,
        assumptions=(
            "Internal pressure only; no weight of contents, support or wind loads.",
            "With the inside diameter, R is the inside radius in the corroded condition, D/2 + c.",
        ),
        limitations=(
            "Thin shells only: P up to 0.665·S·E (wall up to 0.356 times the inside radius). Above that use "
            "mechanical/V-2004.",
            "The minimum thicknesses of UG-16, forming allowances and plate under-tolerance are not applied.",
            "A large sphere full of liquid needs the static head added to P zone by zone and a check of its "
            "supports; neither is part of this calculation.",
        ),
        sources=(UG27D,),
        related=("mechanical/V-2103", "mechanical/V-2004", "mechanical/V-2002", "mechanical/V-2001"),
        formula=lambda v, ctx: evaluate(v, ctx, CALC_ID),
    )
)
