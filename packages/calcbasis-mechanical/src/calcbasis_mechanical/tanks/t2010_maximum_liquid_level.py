"""mechanical/T-2010 — highest liquid level that the shell courses of a tank allow."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import (
    CORROSION,
    DIAMETER,
    GRAVITY_INPUT,
    JOINT,
    OTHER_EDITIONS,
    api650,
    courses,
    optional_zero,
    plan_area,
    positive,
)

CALC_ID = "mechanical/T-2010"


def _formula(v, ctx):
    d = v["diameter"]
    if d > 61.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: API 650 does not allow the 1-foot method above a diameter of 61 m.",
            hint="Use the variable-design-point method.",
        )
    z, product, water = 0.0, [], []
    for number, row in enumerate(v["courses"], 1):
        t = row["thickness"]
        if t <= v["corrosion_allowance"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: nothing is left of course {number} after corrosion.",
                hint="Each thickness has to be larger than corrosion_allowance.",
            )
        stress = row["course_stress"] or v["design_stress"]
        eff = v["joint_efficiency"]
        product.append(z + 0.3 + (t - v["corrosion_allowance"]) * eff * stress / (4.9 * d * v["specific_gravity"]))
        if v["test_stress"] is not None:
            water.append(z + 0.3 + t * eff * v["test_stress"] / (4.9 * d))
        z += row["height"]
    # A course only limits the level if the liquid reaches 0.3 m above its lower edge; the formula gives more than that.
    strength = min(product)
    level = min(strength, z)
    result = {
        "maximum_level": level,
        "strength_level": strength,
        "governing_course": 1.0 + product.index(strength),
        "shell_height": z,
        "capacity": plan_area(d) * level,
    }
    if water:
        result["test_level"] = min(min(water), z)
    if v["wanted_level"] is not None:
        result["utilization"] = 100.0 * v["wanted_level"] / level
        if v["wanted_level"] > level * (1.0 + 1e-9):
            ctx.warn(
                "level_too_high",
                f"The level of {v['wanted_level']:g} m is above the {level:.4g} m that the shell allows.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Highest liquid level for a given tank shell",
        version="1.0.0",
        summary=(
            "Highest product and test water level that the courses of a storage tank shell allow, by the 1-foot method of API 650 "
            "solved for the level, with the course that decides."
        ),
        keywords=(
            "maximum liquid level",
            "safe fill height",
            "tank rerating",
            "heavier product in tank",
            "allowable fill height",
            "最高允许液位",
            "储罐最高液位",
            "安全充装高度",
            "按壁厚反算液位",
        ),
        inputs=(
            DIAMETER,
            courses(
                optional_zero(
                    "course_stress",
                    "Allowable product stress of this course, where it differs from design_stress.",
                    "MPa",
                    "S_i",
                    "design_stress counts for this course",
                )
            ),
            GRAVITY_INPUT,
            positive("design_stress", "Allowable stress for the product, from mechanical/T-1101.", "MPa", "S_d"),
            positive(
                "test_stress",
                "Allowable stress for the hydrostatic test, for the test level.",
                "MPa",
                "S_t",
                required=False,
            ),
            CORROSION,
            JOINT,
            positive("wanted_level", "Level you want to fill to.", "m", "H_w", required=False),
        ),
        outputs=(
            Output("maximum_level", "Highest product level, not above the shell.", "m", "H_max"),
            Output("strength_level", "Highest product level by strength alone.", "m", "H_s"),
            Output("governing_course", "Number of the course that decides, from the bottom.", "1", "k"),
            Output("test_level", "Highest level of the test water, not above the shell.", "m", "H_t"),
            Output("shell_height", "Height of the shell.", "m", "H_0"),
            Output("capacity", "Volume up to the highest product level.", "m**3", "C"),
            Output("utilization", "Wanted over highest level.", "percent", "η"),
        ),
        formulas=(
            "H_i = z_i + 0.3 + (t_i − CA)·E·S_i/(4.9·D·G), D and H in m, S in MPa, t in mm",
            "H_s = min H_i, H_max = min(H_s, H_0), S_i = S_d unless given",
            "H_t = min(z_i + 0.3 + t_i·E·S_t/(4.9·D), H_0)",
            "C = π·D²·H_max/4, η = H_w/H_max",
        ),
        assumptions=(
            "z_i is the height of the lower edge of a course. The stress 0.3 m above this edge decides.",
            "The thickness less corrosion allowance is what is left at the end of the service life.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Only for diameters up to 61 m. An old tank with thinned plates needs the rules of API 653.",
            "Leave height for floating roofs, overfill protection and sloshing below this level.",
        ),
        sources=(
            api650(
                "5.6.3.2 and Appendix A",
                "The shell formulas solved for the level, with Table A-2a, column 12, as a check.",
            ),
        ),
        related=("mechanical/T-2001", "mechanical/T-1101", "mechanical/T-1001"),
        formula=_formula,
    )
)
