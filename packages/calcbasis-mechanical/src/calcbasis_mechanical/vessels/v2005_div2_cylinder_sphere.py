"""mechanical/V-2005 — cylindrical and spherical shells under internal pressure, ASME VIII-2 (4.3.3, 4.3.5).

Also holds the shared pieces for the other code-specific shell calculations (V-2006 to V-2009).
"""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v2002_cylinder_thickness import (
    ALLOWED_PRESSURE,
    CORROSION,
    INSIDE_DIAMETER,
    NOMINAL_THICKNESS,
    OUTSIDE_DIAMETER,
    PRESSURE,
    REQUIRED,
    WITH_ALLOWANCE,
    available_thickness,
    note_thickness,
    which_diameter,
)

CALC_ID = "mechanical/V-2005"

SHAPES = ("cylinder", "sphere")
SHAPE = Param("shape", "Cylindrical shell or spherical shell.", kind="choice", choices=SHAPES)
PRESSURE_RATIO = Output("pressure_ratio", "Design pressure over the maximum allowable pressure.", "1", "P/P_max")
WALL_RATIO = Output(
    "wall_ratio", "Outside over inside diameter at the required thickness.", "1", "K", intermediate=True
)


def design_diameter(v, calc_id: str) -> tuple[bool, float]:
    """Inside diameter in the corroded condition, or the outside diameter as given."""
    inside, d = which_diameter(v, calc_id)
    return inside, d + 2.0 * v["corrosion_allowance"] if inside else d


def linear_thickness(p: float, f: float, d: float, inside: bool, m: float, a: float, calc_id: str) -> float:
    """e from P = m·f·e/(D_i + a·e): e = P·D_i/(m·f − a·P), or P·D_o/(m·f + (2 − a)·P) with the outside diameter."""
    denominator = m * f - a * p if inside else m * f + (2.0 - a) * p
    if denominator <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the pressure is too high for this formula (the denominator is not positive).",
            hint="Check the units of pressure and stress; thick-walled shells need another method.",
        )
    return p * d / denominator


def linear_pressure(e: float, f: float, d: float, inside: bool, m: float, a: float) -> float:
    inner = d if inside else d - 2.0 * e
    return m * f * e / (inner + a * e)


def finish(out: dict, ctx, v, calc_id: str, required: float, d: float, inside: bool, pressure_of) -> dict:
    """Add the common outputs; pressure_of(e) gives the allowable pressure of an available thickness e."""
    note_thickness(out, ctx, v, required)
    outer = d + 2.0 * required if inside else d
    out["wall_ratio"] = outer / (outer - 2.0 * required)
    t = available_thickness(v, calc_id)
    if t is not None:
        if not inside and 2.0 * t >= d:
            raise CalcError(
                "out_of_scope",
                f"{calc_id}: the wall is as thick as the outside radius.",
                hint="Check the nominal thickness and the outside diameter.",
            )
        p_max = pressure_of(t)
        out["maximum_allowable_pressure"] = p_max
        out["pressure_ratio"] = v["design_pressure"] / p_max
    return out


def shell_inputs(stress: Param, joint: Param) -> tuple:
    return (SHAPE, PRESSURE, INSIDE_DIAMETER, OUTSIDE_DIAMETER, stress, joint, CORROSION, NOMINAL_THICKNESS)


SHELL_OUTPUTS = (REQUIRED, WITH_ALLOWANCE, ALLOWED_PRESSURE, PRESSURE_RATIO, WALL_RATIO)

PART_4 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 2, Part 4, 4.3.3 (cylindrical shells) and "
    "4.3.5 (spherical shells)",
    license_status="method_cited",
    note="Cylinder: t = (D/2)·(exp(P/(S·E)) − 1); sphere: t = (D/2)·(exp(0.5·P/(S·E)) − 1), D being the inside "
    "diameter. They are the limit-pressure solutions of a thick shell with the Tresca criterion, "
    "P = S·E·ln(D_o/D) and P = 2·S·E·ln(D_o/D), so they hold for any wall ratio; the outside-diameter forms "
    "used here follow from D_o = D + 2·t. The code text was not read. Both thickness formulas were checked against "
    "transcriptions of 4.3.3.1 and 4.3.5.1 posted by engineers on the CR4 and Eng-Tips forums, which agree with "
    "the forms above; no published worked example was found.",
)

ALLOWABLE_D2 = Param(
    "allowable_stress",
    "Allowable stress S at design temperature from the Division 2 tables.",
    unit="MPa",
    symbol="S",
    hard_min=0.0,
    hard_min_exclusive=True,
)
JOINT_D2 = Param(
    "joint_efficiency",
    "Weld joint efficiency E.",
    unit="1",
    symbol="E",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
)


def exponential_thickness(p: float, se: float, d: float, inside: bool, sphere: bool) -> float:
    x = (0.5 if sphere else 1.0) * p / se
    return d / 2.0 * (math.exp(x) - 1.0) if inside else d / 2.0 * (1.0 - math.exp(-x))


def _formula(v, ctx):
    p = v["design_pressure"]
    se = v["allowable_stress"] * v["joint_efficiency"]
    sphere = v["shape"] == "sphere"
    inside, d = design_diameter(v, CALC_ID)
    required = exponential_thickness(p, se, d, inside, sphere)

    def pressure_of(t: float) -> float:
        ratio = (d + 2.0 * t) / d if inside else d / (d - 2.0 * t)
        return (2.0 if sphere else 1.0) * se * math.log(ratio)

    return finish({}, ctx, v, CALC_ID, required, d, inside, pressure_of)


register(
    Calculation(
        id=CALC_ID,
        name="Cylindrical and spherical shells under internal pressure (ASME VIII-2)",
        version="1.0.0",
        summary=(
            "Required thickness and maximum allowable pressure of a cylindrical or spherical shell under internal "
            "pressure by the design-by-rule formulas of ASME VIII-2, 4.3.3 and 4.3.5."
        ),
        keywords=(
            "ASME VIII-2 cylinder",
            "Division 2 shell thickness",
            "4.3.3",
            "spherical shell",
            "exponential formula",
            "VIII-2 圆筒",
            "VIII-2 球壳",
            "内压圆筒厚度",
        ),
        inputs=shell_inputs(ALLOWABLE_D2, JOINT_D2),
        outputs=SHELL_OUTPUTS,
        formulas=(
            "t = (D/2)·(exp(P/(S·E)) − 1) for a cylinder",
            "t = (D/2)·(exp(0.5·P/(S·E)) − 1) for a sphere",
            "P_max = S·E·ln(D_o/D) for a cylinder, 2·S·E·ln(D_o/D) for a sphere",
        ),
        assumptions=(
            "Internal pressure only; with the inside diameter given, the corrosion allowance is added to the bore.",
        ),
        limitations=(
            "Combined loadings (4.3.10), external pressure and local stresses at nozzles and supports are "
            "separate checks.",
            "The allowable stress must come from the Division 2 tables (V-1103 shows its basis).",
        ),
        sources=(PART_4,),
        related=("mechanical/V-2002", "mechanical/V-2004", "mechanical/V-1103", "mechanical/V-2006"),
        formula=_formula,
    )
)
