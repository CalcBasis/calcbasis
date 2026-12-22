"""mechanical/T-2009 — shell stress of a tank in the hydrostatic test."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import (
    DIAMETER,
    GRAVITY,
    JOINT,
    OTHER_EDITIONS,
    WATER,
    api650,
    courses,
    optional_zero,
    plan_area,
    positive,
)

CALC_ID = "mechanical/T-2009"


def _formula(v, ctx):
    d, level, rows, eff = v["diameter"], v["test_level"], v["courses"], v["joint_efficiency"]
    if d > 61.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: API 650 does not allow the 1-foot method above a diameter of 61 m.",
            hint="Use the variable-design-point method or an elastic analysis.",
        )
    shell = sum(row["height"] for row in rows)
    if level > shell * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the test level of {level:g} m is above the shell of {shell:g} m.",
            hint="Lower the level or add the missing courses.",
        )
    z, worst, highest = 0.0, (-1.0, 0, 0.0), math.inf
    bottom = 0.0
    for number, row in enumerate(rows, 1):
        allowed = (row["course_stress"] or v["test_stress"]) * eff
        stress = 4.9 * d * max(level - z - 0.3, 0.0) / row["thickness"]
        if number == 1:
            bottom = stress
        worst = max(worst, (stress / allowed, -number, stress))
        highest = min(highest, z + 0.3 + allowed * row["thickness"] / (4.9 * d))
        z += row["height"]
    ratio, number, stress = worst
    if ratio > 1.0 + 1e-9:
        ctx.warn("overstressed", f"Course {-number} is above its allowable stress. Test with a lower level.")
    return {
        "utilization": 100.0 * ratio,
        "governing_course": float(-number),
        "governing_stress": stress,
        "bottom_stress": bottom,
        "highest_level": min(highest, shell),
        "stress_level": highest,
        "water_mass": WATER * plan_area(d) * level / 1000.0,
        "bottom_pressure": WATER * GRAVITY * level / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 shell stress in the hydrostatic test",
        version="1.0.0",
        summary=(
            "Hoop stress of every shell course while a storage tank is filled with test water, the course that decides, and the "
            "highest water level the shell can take."
        ),
        keywords=(
            "tank hydrostatic test stress",
            "hydrotest water level tank",
            "tank hydrotest shell check",
            "maximum test fill height",
            "储罐水压试验",
            "充水试验罐壁应力",
            "试水液位",
        ),
        inputs=(
            DIAMETER,
            positive("test_level", "Level of the test water above the tank bottom.", "m", "H_t"),
            courses(
                optional_zero(
                    "course_stress",
                    "Allowable test stress of this course, if it differs from test_stress.",
                    "MPa",
                    "S_ti",
                    "test_stress counts",
                )
            ),
            positive("test_stress", "Allowable stress for the hydrostatic test.", "MPa", "S_t"),
            JOINT,
        ),
        outputs=(
            Output("utilization", "Largest ratio of stress to allowable stress.", "percent", "η"),
            Output("governing_course", "Course with this ratio, counted from the bottom.", "1", "n"),
            Output("governing_stress", "Stress in this course.", "MPa", "σ_n"),
            Output("bottom_stress", "Stress in the bottom course.", "MPa", "σ_1"),
            Output("highest_level", "Highest water level, at most the height of the shell.", "m", "H_max"),
            Output("stress_level", "Water level at which the first course reaches its allowable stress.", "m", "H_S"),
            Output("water_mass", "Mass of the test water.", "t", "m_w"),
            Output("bottom_pressure", "Water pressure on the bottom.", "kPa", "p_b"),
        ),
        formulas=(
            "σ_i = 4.9·D·(H_t − z_i − 0.3)/t_i, D and z in m, t in mm, z_i is the lower edge of course i",
            "η = max σ_i/(E·S_ti), S_ti = S_t if the course has no value of its own",
            "H_S = min(z_i + 0.3 + E·S_ti·t_i/(4.9·D)), H_max = min(H_S, ΣW_i)",
            "m_w = ρ_w·π·D²/4·H_t, p_b = ρ_w·g·H_t, ρ_w = 1000 kg/m³",
        ),
        assumptions=(
            "New plates with their nominal thickness, no corrosion allowance taken off.",
            "The stress counts 0.3 m above the lower edge of each course (1-foot method).",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Only for diameters up to 61 m. Soil and foundation have to carry the water too.",
            "Not for an air pressure above the water; see mechanical/T-2006.",
        ),
        sources=(api650("5.6.2.2 and 5.6.3", "Test stress on nominal plates, formula for the test thickness."),),
        related=("mechanical/T-2001", "mechanical/T-2010", "mechanical/T-1101"),
        formula=_formula,
    )
)
