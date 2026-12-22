"""mechanical/T-7001 — smallest acceptable thickness of a shell course in service (API 653)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import CORROSION, DIAMETER, positive
from ._inservice import (
    CONTENTS,
    COURSE,
    FOOT,
    HOOP,
    INSPECTOR,
    JOINT_IN_SERVICE,
    OTHER_EDITIONS,
    SMALLEST_THICKNESS,
    TENSILE,
    YIELD,
    allowable_stress,
    api653,
    check_diameter,
)

CALC_ID = "mechanical/T-7001"


def _formula(v, ctx):
    d = v["diameter"]
    check_diameter(CALC_ID, d)
    stress = allowable_stress(v["yield_strength"], v["tensile_strength"], v["course_position"] == "lower_two")
    head = v["liquid_height"] - (FOOT if v["extent"] == "course" else 0.0)
    calculated = HOOP * max(head, 0.0) * d * v["specific_gravity"] / (stress * v["joint_efficiency"])
    smallest = max(calculated, SMALLEST_THICKNESS)
    required = smallest + v["corrosion_allowance"]
    out = {
        "required_thickness": required,
        "minimum_thickness": smallest,
        "calculated_thickness": calculated,
        "allowable_stress": stress,
        "smallest_spot": 0.6 * smallest + v["corrosion_allowance"],
    }
    if v["measured_thickness"] is not None:
        out["utilization"] = 100.0 * required / v["measured_thickness"]
        out["spare_thickness"] = v["measured_thickness"] - required
        if v["measured_thickness"] < required * (1.0 - 1e-9):
            ctx.warn("too_thin", "The course is too thin. Repair it, lower the liquid level or retire the tank.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="API 653 minimum thickness of an in-service tank shell",
        version="1.0.0",
        summary=(
            "Smallest thickness a corroded course of a welded storage tank may have, from the liquid level and the steel, "
            "and the reserve of the measured plate."
        ),
        keywords=(
            "API 653 tmin",
            "retirement thickness tank shell",
            "corroded tank shell minimum thickness",
            "in-service tank shell evaluation",
            "在役储罐",
            "罐壁最小允许厚度",
            "腐蚀罐壁还能用吗",
        ),
        inputs=(
            DIAMETER,
            positive(
                "liquid_height",
                "Height of the highest liquid level above the lower edge of the course, or above the lowest point of the spot.",
                "m",
                "H",
            ),
            CONTENTS,
            JOINT_IN_SERVICE,
            YIELD,
            TENSILE,
            COURSE,
            Param(
                "extent",
                "What is checked: course for a whole shell course, spot for a thinned area or a nozzle.",
                kind="choice",
                choices=("course", "spot"),
                default="course",
                default_reason="a whole course",
            ),
            CORROSION,
            positive(
                "measured_thickness", "Measured thickness that decides for the course.", "mm", "t_1", required=False
            ),
        ),
        outputs=(
            Output("required_thickness", "Thickness needed today, with the corrosion allowance.", "mm", "t_req"),
            Output("minimum_thickness", "Smallest acceptable thickness at the next inspection.", "mm", "t_min"),
            Output("calculated_thickness", "Thickness from the liquid pressure alone.", "mm", "t_c"),
            Output("allowable_stress", "Allowable stress of the course.", "MPa", "S"),
            Output("smallest_spot", "Smallest thickness at a single point of a corroded area.", "mm", "t_2,min"),
            Output("utilization", "Needed thickness over measured thickness.", "percent", "η"),
            Output("spare_thickness", "Measured thickness minus needed thickness.", "mm", "Δt"),
        ),
        formulas=(
            "S = min(0.80·Y, 0.429·T) in the two lower courses, min(0.88·Y, 0.472·T) above, T ≤ 551.6 MPa",
            "t_c = 4.90·(H − 0.305)·D·G/(S·E) for a course, 4.90·H·D·G/(S·E) for a spot, D and H in m, t in mm, S in MPa",
            "t_min = max(t_c, 2.54 mm), t_req = t_min + CA, t_2,min = 0.6·t_min + CA",
            "η = t_req/t_1, Δt = t_1 − t_req",
        ),
        assumptions=(
            "The factor 2.6 of the standard, for inches, feet and lbf/in², is converted exactly.",
            "CA is the loss until the next inspection.",
        ),
        limitations=(
            OTHER_EDITIONS,
            INSPECTOR,
            "Only the liquid load. Wind, vacuum, earthquakes, temperature above 93 °C and nozzle loads need their own checks.",
            "Welded tanks up to 61 m only. Rebuilt tanks use the stresses of the current standard.",
        ),
        sources=(api653("4.3.2.1 and 4.3.3.1", "Formulas, allowable stresses, values for unknown steel."),),
        related=("mechanical/T-7002", "mechanical/T-7003", "mechanical/T-7004", "mechanical/T-2001"),
        formula=_formula,
    )
)
