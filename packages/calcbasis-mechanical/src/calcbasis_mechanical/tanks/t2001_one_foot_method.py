"""mechanical/T-2001 — shell course thickness by the 1-foot method of API 650."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import (
    CORROSION,
    DIAMETER,
    GRAVITY_INPUT,
    JOINT,
    OTHER_EDITIONS,
    api650,
    minimum_shell,
    optional_zero,
    positive,
)

CALC_ID = "mechanical/T-2001"


def _formula(v, ctx):
    d, allowance = v["diameter"], v["corrosion_allowance"]
    if d > 61.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: API 650 does not allow the 1-foot method above a diameter of 61 m.",
            hint="Use the variable-design-point method.",
        )
    column = v["liquid_level"] - v["course_bottom"]
    test_column = (v["liquid_level"] if v["test_level"] is None else v["test_level"]) - v["course_bottom"]
    if column <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the course lies above the liquid level.",
            hint="course_bottom is the height of the lower edge of the course above the tank bottom.",
        )
    load, test_load = (4.9 * d * max(h - 0.3, 0.0) for h in (column, test_column))
    load *= v["specific_gravity"]
    eff = v["joint_efficiency"]
    design = load / (v["design_stress"] * eff) + allowance
    test = test_load / (v["test_stress"] * eff)
    least = minimum_shell(d, v["course_bottom"] == 0.0)
    required = max(design, test, least)
    result = {
        "required_thickness": required,
        "design_thickness": design,
        "test_thickness": test,
        "minimum_thickness": least,
        "liquid_height": column,
        "governing": 1.0 + [design, test, least].index(required),
    }
    if required > 45.0:
        ctx.warn("above_plate_limit", "API 650 limits shell plates to 45 mm. Use a stronger plate or a lower tank.")
    if v["nominal_thickness"] is not None:
        t = v["nominal_thickness"]
        if t <= allowance:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: nothing is left of the plate after corrosion.",
                hint="nominal_thickness has to be larger than corrosion_allowance.",
            )
        result["product_stress"] = load / (eff * (t - allowance))
        result["hydrotest_stress"] = test_load / (eff * t)
        result["utilization"] = 100.0 * required / t
        if required > t * (1.0 + 1e-9):
            ctx.warn("too_thin", f"The course needs {required:.4g} mm, more than the given {t:g} mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 shell thickness by the 1-foot method",
        version="1.0.0",
        summary=(
            "Thickness of a course of a storage tank shell for the product and for the water test by the 1-foot method of API 650, "
            "with the smallest thickness for the diameter and the stresses in a chosen plate."
        ),
        keywords=(
            "one-foot method",
            "1-foot method",
            "tank shell thickness",
            "API 650 shell course",
            "oil tank wall thickness",
            "罐壁厚度",
            "一英尺法",
            "定设计点法",
            "储罐壁厚",
            "圈板厚度",
        ),
        inputs=(
            DIAMETER,
            positive("liquid_level", "Design liquid level above the tank bottom.", "m", "H_L"),
            optional_zero(
                "course_bottom",
                "Height of the lower edge of the course above the tank bottom.",
                "m",
                "z",
                "bottom course",
            ),
            GRAVITY_INPUT,
            positive("design_stress", "Allowable stress for the product, from mechanical/T-1101.", "MPa", "S_d"),
            positive("test_stress", "Allowable stress for the hydrostatic test.", "MPa", "S_t"),
            CORROSION,
            JOINT,
            positive(
                "test_level",
                "Water level in the test. Left out, it is the design liquid level.",
                "m",
                "H_t",
                required=False,
            ),
            positive("nominal_thickness", "Nominal thickness of the plate to check.", "mm", "t_n", required=False),
        ),
        outputs=(
            Output("required_thickness", "Smallest nominal thickness of the course.", "mm", "t_req"),
            Output("design_thickness", "Thickness for the product, with corrosion allowance.", "mm", "t_d"),
            Output("test_thickness", "Thickness for the hydrostatic test.", "mm", "t_t"),
            Output("minimum_thickness", "Smallest nominal thickness for the diameter.", "mm", "t_min"),
            Output("liquid_height", "Liquid above the lower edge of the course.", "m", "H"),
            Output("governing", "1 = product, 2 = hydrostatic test, 3 = smallest thickness.", "1", "k"),
            Output("product_stress", "Stress in the corroded plate from the product.", "MPa", "σ_d"),
            Output("hydrotest_stress", "Stress in the new plate in the test.", "MPa", "σ_t"),
            Output("utilization", "Needed over given nominal thickness.", "percent", "η"),
        ),
        formulas=(
            "H = H_L − z",
            "t_d = 4.9·D·(H − 0.3)·G/(E·S_d) + CA, D and H in m, S in MPa, t in mm",
            "t_t = 4.9·D·(H_t − z − 0.3)/(E·S_t)",
            "t_req = max(t_d, t_t, t_min)",
            "t_min by diameter: 5 mm below 15 m, 6 mm below 36 m, 8 mm to 60 m, 10 mm above; 6 mm in the bottom course above 3.2 m",
            "σ_d = 4.9·D·(H − 0.3)·G/(E·(t_n − CA)), σ_t = 4.9·D·(H_t − z − 0.3)/(E·t_n), η = t_req/t_n",
        ),
        assumptions=(
            "The stress 0.3 m above the lower edge of a course decides, because the course or bottom below holds the edge.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Only for diameters up to 61 m. Wind, vacuum and earthquake can ask for more thickness.",
            "A lower course may not be thinner than the one above it needs, where the upper plate has a lower allowable stress.",
            "For Appendix A tanks use 145 MPa for both stresses, a joint efficiency of 0.85 or 0.70, at least the weight of water, "
            "and at most 13 mm.",
        ),
        sources=(
            api650(
                "5.6.1.1, 5.6.3 and Appendix A",
                "Formulas in SI units, limit of the diameter, smallest thicknesses, and Table A-2a as a check.",
            ),
        ),
        related=("mechanical/T-1101", "mechanical/T-2010", "mechanical/T-2003", "mechanical/T-3001"),
        formula=_formula,
    )
)
