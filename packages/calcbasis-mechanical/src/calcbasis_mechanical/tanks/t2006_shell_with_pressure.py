"""mechanical/T-2006 — shell thickness of an anchored tank with internal pressure."""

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
from ._pressure import check_internal

CALC_ID = "mechanical/T-2006"


def _formula(v, ctx):
    d, allowance, p, g = v["diameter"], v["corrosion_allowance"], v["internal_pressure"], v["specific_gravity"]
    check_internal(CALC_ID, p)
    if d > 61.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: API 650 does not allow the 1-foot method above a diameter of 61 m.",
            hint="Add the head P/(9.8·G) to the liquid level in the variable-design-point method.",
        )
    head = v["liquid_level"] - v["course_bottom"]
    if head <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the course lies above the liquid level.",
            hint="The course that holds the liquid surface needs more than any course above it.",
        )
    eff = v["joint_efficiency"]

    def thickness(column: float, gravity: float, stress: float) -> float:
        return 4.9 * d * max(column - 0.3, 0.0) * gravity / (stress * eff)

    added, added_test = p / (9.8 * g), p / 9.8
    design = thickness(head + added, g, v["design_stress"]) + allowance
    test = thickness(head + added_test, 1.0, v["test_stress"])
    least = minimum_shell(d, v["course_bottom"] == 0.0)
    plain = max(thickness(head, g, v["design_stress"]) + allowance, thickness(head, 1.0, v["test_stress"]), least)
    required = max(design, test, least)
    result = {
        "required_thickness": required,
        "design_thickness": design,
        "test_thickness": test,
        "minimum_thickness": least,
        "added_head": added,
        "thickness_without": plain,
        "governing": 1.0 + [design, test, least].index(required),
    }
    t = v["nominal_thickness"]
    if t is not None:
        result["utilization"] = 100.0 * required / t
        # Air at 1.25·P stands above the water in the test of F.7.6.
        result["pressure_test_stress"] = 4.9 * d * max(head + 1.25 * p / 9.8 - 0.3, 0.0) / (t * eff)
        if required > t * (1.0 + 1e-9):
            ctx.warn("too_thin", f"The course needs {required:.4g} mm, more than the given {t:g} mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix F shell thickness with internal pressure",
        version="1.0.0",
        summary=(
            "Shell thickness of an anchored storage tank with gas pressure up to 18 kPa: the pressure counts as extra liquid height "
            "in the 1-foot method."
        ),
        keywords=(
            "tank shell internal pressure",
            "Appendix F shell thickness",
            "gas blanketed tank shell",
            "pressure as liquid head",
            "内压储罐壁厚",
            "氮封储罐罐壁",
            "内压折算液柱",
        ),
        inputs=(
            DIAMETER,
            positive("liquid_level", "Design liquid level above the tank bottom.", "m", "H_L"),
            optional_zero(
                "course_bottom",
                "Height of the lower edge of the course above the tank bottom.",
                "m",
                "z",
                "the bottom course",
            ),
            GRAVITY_INPUT,
            positive("internal_pressure", "Design pressure of the gas above the liquid.", "kPa", "P"),
            positive("design_stress", "Allowable stress for the product.", "MPa", "S_d"),
            positive("test_stress", "Allowable stress for the hydrostatic test.", "MPa", "S_t"),
            CORROSION,
            JOINT,
            positive("nominal_thickness", "Nominal thickness to check.", "mm", "t_n", required=False),
        ),
        outputs=(
            Output("required_thickness", "Smallest nominal thickness of the course.", "mm", "t_req"),
            Output("design_thickness", "Thickness for product and pressure, with corrosion allowance.", "mm", "t_d"),
            Output("test_thickness", "Thickness for water and pressure.", "mm", "t_t"),
            Output("minimum_thickness", "Smallest nominal thickness for the diameter.", "mm", "t_min"),
            Output("added_head", "Liquid height that stands for the pressure.", "m", "ΔH"),
            Output("thickness_without", "Needed thickness without the pressure.", "mm", "t_0"),
            Output("governing", "1 = product, 2 = test, 3 = smallest thickness.", "1", "k"),
            Output("pressure_test_stress", "Stress with water and 1.25 times the pressure.", "MPa", "σ_t"),
            Output("utilization", "Needed over given nominal thickness.", "percent", "η"),
        ),
        formulas=(
            "ΔH = P/(9.8·G), P in kPa, ΔH in m, H = H_L − z",
            "t_d = 4.9·D·(H + ΔH − 0.3)·G/(S_d·E) + CA, D and H in m, t in mm, S in MPa",
            "t_t = 4.9·D·(H + P/9.8 − 0.3)/(S_t·E)",
            "t_req = max(t_d, t_t, t_min), t_0 the same with P = 0",
            "σ_t = 4.9·D·(H + 1.25·P/9.8 − 0.3)/(t_n·E), η = t_req/t_n",
        ),
        assumptions=(
            "The pressure is the same everywhere in the gas space.",
            "The formula t_t puts the design pressure on the test water; the air test itself goes to 1.25·P.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "API 650 asks for this only if the pressure lifts shell and roof and the tank is anchored; see mechanical/T-4007.",
            "Only for diameters up to 61 m and pressures up to 18 kPa. The roof needs the rules of API 620 too.",
        ),
        sources=(
            api650("F.1.3, F.7.1, F.7.6, 5.6.1.1 and 5.6.3", "Liquid height for the pressure and the 1-foot method."),
        ),
        related=("mechanical/T-2001", "mechanical/T-4007", "mechanical/T-4003"),
        formula=_formula,
    )
)
