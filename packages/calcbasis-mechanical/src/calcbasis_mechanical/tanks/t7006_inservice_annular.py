"""mechanical/T-7006 — annular plate of a tank in service (API 653)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import CORROSION, DIAMETER, positive
from ._inservice import CONTENTS, FOOT, INCH, INSPECTOR, KSI, OTHER_EDITIONS, api653

CALC_ID = "mechanical/T-7006"
STRESS_LIMITS = (24.3, 27.0, 29.7, 32.4)
PLATE_LIMITS = (0.75, 1.0, 1.25, 1.5)


def _formula(v, ctx):
    if v["specific_gravity"] >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: this rule is for liquids lighter than water.",
            hint="From a specific gravity of 1 the annular plate table for new tanks in API 650 counts.",
        )
    if v["liquid_height"] <= FOOT:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the liquid level has to be more than 0.305 m above the bottom.",
            hint="Enter the design liquid level.",
        )
    shell = v["shell_thickness"] / INCH
    ksi = 2.34 * (v["diameter"] / FOOT) * (v["liquid_height"] / FOOT - 1.0) / shell / 1000.0
    if ksi >= STRESS_LIMITS[-1]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the stress of {ksi * KSI:.4g} MPa is outside Table 4-4, which ends below 223.4 MPa.",
            hint="A stress analysis of the joint of shell and bottom is needed.",
        )
    column = 1 + sum(ksi >= limit for limit in STRESS_LIMITS)
    line = 1 + sum(shell > limit * (1.0 + 1e-9) for limit in PLATE_LIMITS)
    required = v["table_thickness"] + v["corrosion_allowance"]
    ratio = required / v["measured_thickness"]
    if ratio > 1.0 + 1e-9:
        ctx.warn("annular_too_thin", "The annular plate is too thin. Repair it or lower the liquid level.")
    if v["projection"] is not None and v["projection"] < 0.375 * INCH * (1.0 - 1e-9):
        ctx.warn(
            "projection_too_short", "The plate has to stand out at least 9.5 mm beyond the weld outside the shell."
        )
    if v["edge_thickness"] is not None and v["edge_thickness"] < 0.1 * INCH * (1.0 - 1e-9):
        ctx.warn("edge_too_thin", "The plate outside the shell needs at least 2.54 mm.")
    return {
        "utilization": 100.0 * ratio,
        "required_thickness": required,
        "shell_stress": ksi * KSI,
        "table_row": float(line),
        "table_column": float(column),
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 653 annular plate of an in-service tank",
        version="1.0.0",
        summary=(
            "Stress in the bottom course that picks the row and column of the annular plate table of API 653, and the check "
            "of the measured plate and its outer edge."
        ),
        keywords=(
            "API 653 annular plate minimum thickness",
            "Table 4-4 annular bottom plate",
            "corroded annular ring",
            "bottom edge projection tank",
            "在役环形边缘板",
            "边缘板腐蚀",
            "罐底边缘板最小厚度",
        ),
        inputs=(
            DIAMETER,
            positive("liquid_height", "Highest liquid level above the bottom.", "m", "H"),
            CONTENTS,
            positive("shell_thickness", "Thickness of the bottom course as it was built.", "mm", "t"),
            positive(
                "table_thickness",
                "Value of API 653, Table 4-4, in the row and column that this calculation gives.",
                "mm",
                "t_T",
            ),
            positive(
                "measured_thickness", "Measured thickness of the annular plate, without single pits.", "mm", "t_a"
            ),
            CORROSION,
            positive("projection", "Plate outside the outer weld of the shell.", "mm", "c", False),
            positive("edge_thickness", "Thickness of this projection at the toe of the weld.", "mm", "t_e", False),
        ),
        outputs=(
            Output("utilization", "Needed thickness over measured thickness.", "percent", "η"),
            Output("required_thickness", "Needed thickness with the corrosion allowance.", "mm", "t_req"),
            Output("shell_stress", "Stress in the bottom course for the table.", "MPa", "σ"),
            Output("table_row", "Row of Table 4-4, counted from the thinnest shell.", "1", "i"),
            Output("table_column", "Column of Table 4-4, counted from the lowest stress.", "1", "j"),
        ),
        formulas=(
            "σ = 2.34·D·(H − 1)/t in lbf/in², D and H in ft, t in in",
            "Rows end at t = 19.05, 25.4, 31.75 and 38.1 mm; columns end below σ = 167.5, 186.2, 204.8 and 223.4 MPa",
            "t_req = t_T + CA, η = t_req/t_a",
            "c ≥ 9.5 mm, t_e ≥ 2.54 mm",
        ),
        assumptions=("The foundation carries the annular plate over its whole width.",),
        limitations=(
            OTHER_EDITIONS,
            INSPECTOR,
            "The numbers of Table 4-4 are not in this calculation; read them in the standard.",
            "Only for a specific gravity below 1 and without earthquakes.",
        ),
        sources=(api653("4.4.7.7, 4.4.8 and Table 4-4", "Stress for the table, its limits, the outer edge."),),
        related=("mechanical/T-7005", "mechanical/T-3001", "mechanical/T-6006"),
        formula=_formula,
    )
)
