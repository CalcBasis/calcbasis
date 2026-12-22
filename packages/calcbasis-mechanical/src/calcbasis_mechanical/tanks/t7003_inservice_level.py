"""mechanical/T-7003 — highest liquid level of a corroded tank (API 653)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, optional_zero, positive
from ._inservice import (
    CONTENTS,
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
    test_stress,
)

CALC_ID = "mechanical/T-7003"


def _formula(v, ctx):
    d, eff = v["diameter"], v["joint_efficiency"]
    check_diameter(CALC_ID, d)
    z, product, test = 0.0, None, None
    for number, row in enumerate(v["courses"], 1):
        lower = number <= 2
        plate = row["thickness"] - v["corrosion_allowance"]
        if plate <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the corrosion allowance uses up course {number}.",
                hint="Check the measured thickness and the allowance.",
            )
        if plate < SMALLEST_THICKNESS * (1.0 - 1e-9):
            ctx.warn("too_thin", f"Course {number} will have less than 2.54 mm, the smallest thickness of API 653.")
        strength = allowable_stress(v["yield_strength"], v["tensile_strength"], lower) * eff
        level = z + FOOT + strength * plate / (HOOP * d * v["specific_gravity"])
        if product is None or level < product[0]:
            product = (level, number)
        strength = test_stress(v["yield_strength"], v["tensile_strength"], lower) * eff
        level = z + FOOT + strength * row["thickness"] / (HOOP * d)
        if test is None or level < test[0]:
            test = (level, number)
        z += row["height"]
    design = z if v["design_level"] is None else v["design_level"]
    if design > z * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the design level of {design:g} m is above the shell of {z:g} m.",
            hint="Lower the level or add the missing courses.",
        )
    level = min(product[0], design)
    if product[0] < design * (1.0 - 1e-9):
        ctx.warn(
            "level_reduced", f"Course {product[1]} is too thin for the design level. Lower the level or repair it."
        )
    return {
        "allowable_level": level,
        "stress_level": product[0],
        "governing_course": float(product[1]),
        "lost_height": design - level,
        "utilization": 100.0 * design / product[0],
        "test_level": min(test[0], z),
        "test_course": float(test[1]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 653 liquid level of a corroded tank",
        version="1.0.0",
        summary=(
            "Highest product level and highest test water level of an existing welded tank from the measured thickness of "
            "its shell courses."
        ),
        keywords=(
            "API 653 rerate tank fill height",
            "corroded tank safe fill height",
            "maximum level in-service tank",
            "hydrostatic test height existing tank",
            "在役储罐允许液位",
            "腐蚀储罐降液位",
            "旧储罐最高液位",
        ),
        inputs=(
            DIAMETER,
            Param(
                "courses",
                "Shell courses from the bottom up, one row for each course.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    positive("height", "Height of the course.", "m", "W_i"),
                    positive("thickness", "Measured thickness that decides for the course.", "mm", "t_i"),
                ),
            ),
            CONTENTS,
            JOINT_IN_SERVICE,
            YIELD,
            TENSILE,
            optional_zero(
                "corrosion_allowance", "Loss until the next inspection.", "mm", "CA", "no further corrosion given"
            ),
            positive(
                "design_level", "Design liquid level above the bottom. Without it: top of the shell.", "m", "H_d", False
            ),
        ),
        outputs=(
            Output("allowable_level", "Highest product level above the bottom.", "m", "H_max"),
            Output("stress_level", "Level from the shell stress alone.", "m", "H_S"),
            Output("governing_course", "Course that decides, counted from the bottom.", "1", "n"),
            Output("lost_height", "Height lost against the design level.", "m", "Δh"),
            Output("utilization", "Design level over the level from the shell stress.", "percent", "η"),
            Output("test_level", "Highest level of test water, at most the top of the shell.", "m", "H_t"),
            Output("test_course", "Course that decides in the water test.", "1", "n_t"),
        ),
        formulas=(
            "H_S = min(z_i + 0.305 + S_i·E·(t_i − CA)/(4.90·D·G)), D and H in m, t in mm, S in MPa",
            "H_max = min(H_S, H_d), Δh = H_d − H_max, η = H_d/H_S",
            "H_t = min(z_i + 0.305 + S_ti·E·t_i/(4.90·D)), at most ΣW_i",
            "S_i = min(0.80·Y, 0.429·T) in the two lower courses, min(0.88·Y, 0.472·T) above, T ≤ 551.6 MPa",
            "S_ti = min(0.88·Y, 0.472·T) in the two lower courses, min(0.90·Y, 0.519·T) above",
        ),
        assumptions=("All courses are of the same steel with the same joint efficiency.",),
        limitations=(
            OTHER_EDITIONS,
            INSPECTOR,
            "The stresses are for existing welded tanks, not for rebuilt or riveted ones, up to 61 m in diameter.",
            "Whole courses only. A thinned spot can set a lower level; see mechanical/T-7002.",
        ),
        sources=(api653("4.3.1.5, 4.3.3.1 and 4.3.3.2", "Formulas solved for the height, test height."),),
        related=("mechanical/T-7001", "mechanical/T-7002", "mechanical/T-2010", "mechanical/T-2009"),
        formula=_formula,
    )
)
