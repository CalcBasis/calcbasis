"""mechanical/T-7002 — corroded area and pits in a tank shell (API 653)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CORROSION, DIAMETER, positive
from ._inservice import (
    CONTENTS,
    COURSE,
    FOOT,
    HOOP,
    INCH,
    INSPECTOR,
    OTHER_EDITIONS,
    SMALLEST_THICKNESS,
    TENSILE,
    YIELD,
    allowable_stress,
    api653,
    check_diameter,
)

CALC_ID = "mechanical/T-7002"


def _formula(v, ctx):
    d, least = v["diameter"], v["least_thickness"]
    check_diameter(CALC_ID, d)
    readings = [row["reading"] for row in v["readings"]]
    average = math.fsum(readings) / len(readings)
    if average < least * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the average of the readings, {average:.4g} mm, is below the least thickness of {least:g} mm.",
            hint="least_thickness is the thinnest point of the whole area.",
        )
    length = min(3.7 * math.sqrt(d / FOOT * least / INCH), 40.0) * INCH
    stress = allowable_stress(v["yield_strength"], v["tensile_strength"], v["course_position"] == "lower_two")
    smallest = max(
        HOOP * v["liquid_height"] * d * v["specific_gravity"] / (stress * v["joint_efficiency"]), SMALLEST_THICKNESS
    )
    for_average = smallest + v["corrosion_allowance"]
    for_point = 0.6 * smallest + v["corrosion_allowance"]
    ratios = (for_average / average, for_point / least)
    if ratios[0] > 1.0 + 1e-9:
        ctx.warn("average_too_thin", "The average over the critical length is too thin.")
    if ratios[1] > 1.0 + 1e-9:
        ctx.warn("point_too_thin", "The thinnest point is too thin.")
    out = {
        "utilization": 100.0 * max(ratios),
        "governing": 1.0 if ratios[0] >= ratios[1] else 2.0,
        "critical_length": length,
        "average_thickness": average,
        "minimum_thickness": smallest,
        "required_average": for_average,
        "required_point": for_point,
        "pit_floor": 0.5 * smallest,
    }
    if v["pit_remaining"] is not None and v["pit_remaining"] < 0.5 * smallest * (1.0 - 1e-9):
        ctx.warn("pit_too_deep", "A pit leaves less than half of the smallest thickness and may not be ignored.")
    if v["pit_length"] > 2.0 * INCH * (1.0 + 1e-9):
        ctx.warn("pits_too_close", "Pits on one vertical line add up to more than 51 mm within 203 mm.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="API 653 locally thinned area and pits in a tank shell",
        version="1.0.0",
        summary=(
            "Length over which a corroded area of a tank shell may be averaged, and whether the average, the thinnest "
            "point and the pits are still acceptable."
        ),
        keywords=(
            "API 653 locally thinned area",
            "corroded area averaging length tank shell",
            "pitting in tank shell",
            "t1 t2 inspection of corrosion areas",
            "罐壁局部减薄",
            "罐壁点蚀",
            "腐蚀区平均厚度",
        ),
        inputs=(
            DIAMETER,
            positive("least_thickness", "Thinnest point of the area, without scattered pits.", "mm", "t_2"),
            Param(
                "readings",
                "Readings along the worst vertical line, equally spaced over the critical length. At least five.",
                kind="table",
                min_rows=5,
                max_rows=200,
                fields=(positive("reading", "Measured thickness.", "mm", "t_i"),),
            ),
            positive("liquid_height", "Highest liquid level above the lower end of the critical length.", "m", "H"),
            CONTENTS,
            YIELD,
            TENSILE,
            COURSE,
            Param(
                "joint_efficiency",
                "Joint efficiency. Use the value of the weld if the area is near a weld.",
                symbol="E",
                default=1.0,
                default_reason="the area is away from welds by at least 25 mm and twice the plate thickness",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            CORROSION,
            positive("pit_remaining", "Plate left under the deepest scattered pit.", "mm", "t_p", required=False),
            Param(
                "pit_length",
                "Sum of the pit sizes on one vertical line within 203 mm (8 in).",
                unit="mm",
                symbol="d_s",
                default=0.0,
                default_reason="no pits given",
                hard_min=0.0,
                hard_max=203.2,
            ),
        ),
        outputs=(
            Output("utilization", "Largest ratio of needed to measured thickness.", "percent", "η"),
            Output("governing", "What decides: 1 = average, 2 = thinnest point.", "1", "k"),
            Output("critical_length", "Longest vertical length over which readings may be averaged.", "mm", "L"),
            Output("average_thickness", "Average of the readings.", "mm", "t_1"),
            Output("minimum_thickness", "Smallest acceptable thickness at this height.", "mm", "t_min"),
            Output("required_average", "Needed average thickness.", "mm", "t_1,min"),
            Output("required_point", "Needed thickness at the thinnest point.", "mm", "t_2,min"),
            Output("pit_floor", "Smallest plate under a scattered pit.", "mm", "t_p,min"),
        ),
        formulas=(
            "L = 3.7·√(D·t_2) ≤ 40 in, D in ft, t_2 and L in in",
            "t_1 = Σt_i/n, n ≥ 5",
            "t_min = max(4.90·H·D·G/(S·E), 2.54 mm), D and H in m, S in MPa",
            "S = min(0.80·Y, 0.429·T) in the two lower courses, min(0.88·Y, 0.472·T) above, T ≤ 551.6 MPa",
            "t_1,min = t_min + CA, t_2,min = 0.6·t_min + CA, η = max(t_1,min/t_1, t_2,min/t_2)",
            "Pits: t_p,min = 0.5·t_min, d_s ≤ 51 mm within 203 mm",
        ),
        assumptions=(
            "The readings are equally spaced and lie within the critical length L of the worst vertical line.",
        ),
        limitations=(
            OTHER_EDITIONS,
            INSPECTOR,
            "Not for cracks, laminations or severe pitting, and not for loads other than the liquid.",
            "Welded tanks up to 61 m only.",
        ),
        sources=(api653("4.3.2 and 4.3.3.1 b, Figures 4-1 and 4-2", "Critical length, limits for areas and pits."),),
        related=("mechanical/T-7001", "mechanical/T-7003", "mechanical/T-7004"),
        formula=_formula,
    )
)
