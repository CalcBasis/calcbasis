"""mechanical/T-2004 — shell of a small tank by API 650, Appendix A."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    CORROSION,
    DIAMETER,
    GRAVITY_INPUT,
    OTHER_EDITIONS,
    api650,
    minimum_shell,
    optional_zero,
    positive,
)

CALC_ID = "mechanical/T-2004"
STRESS = 145.0
THICKEST = 13.0
EFFICIENCY = {"spot": 0.85, "none": 0.70}


def _formula(v, ctx):
    d, allowance, eff = v["diameter"], v["corrosion_allowance"], EFFICIENCY[v["radiography"]]
    head = v["liquid_level"] - v["course_bottom"]
    if head <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the course lies above the liquid level.",
            hint="course_bottom is the height of the lower edge of the course above the tank bottom.",
        )
    if v["specific_gravity"] < 1.0:
        ctx.warn("water_counts", "Appendix A counts at least the weight of water, so G = 1 is used.")
    per_mm = 4.9 * d * max(v["specific_gravity"], 1.0) / (eff * STRESS)
    calculated = per_mm * max(head - 0.3, 0.0) + allowance
    least = minimum_shell(d, v["course_bottom"] == 0.0)
    required = max(calculated, least)
    if required > THICKEST * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the course needs {required:.4g} mm; Appendix A stops at plates of 13 mm.",
            hint="Use mechanical/T-2001 with the allowable stress of the steel.",
        )
    result = {
        "required_thickness": required,
        "calculated_thickness": calculated,
        "minimum_thickness": least,
        "liquid_height": head,
        "joint_efficiency": eff,
        "highest_level": v["course_bottom"] + 0.3 + (THICKEST - allowance) / per_mm,
    }
    t = v["nominal_thickness"]
    if t is not None:
        if t > THICKEST * (1.0 + 1e-9):
            ctx.warn("above_limit", "Appendix A does not allow shell plates above 13 mm.")
        result["utilization"] = 100.0 * required / t
        if required > t * (1.0 + 1e-9):
            ctx.warn("too_thin", f"The course needs {required:.4g} mm, more than the given {t:g} mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix A shell thickness of small tanks",
        version="1.0.0",
        summary=(
            "Shell thickness of a small storage tank by the simple rules of API 650, Appendix A: one allowable stress for all "
            "steels, a joint efficiency, and plates up to 13 mm."
        ),
        keywords=(
            "API 650 Appendix A",
            "small tank shell thickness",
            "optional design basis small tanks",
            "tank joint efficiency 0.85",
            "小型储罐壁厚",
            "附录 A 小罐",
            "小储罐简化设计",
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
            CORROSION,
            Param(
                "radiography",
                "Radiography of the vertical welds.",
                kind="choice",
                choices=tuple(EFFICIENCY),
                default="spot",
                default_reason="API 650, A.3.4; none needs an agreement of purchaser and manufacturer",
            ),
            positive("nominal_thickness", "Nominal thickness to check.", "mm", "t_n", required=False),
        ),
        outputs=(
            Output("required_thickness", "Smallest nominal thickness of the course.", "mm", "t_req"),
            Output("calculated_thickness", "Thickness from the liquid, with corrosion allowance.", "mm", "t"),
            Output("minimum_thickness", "Smallest nominal thickness for the diameter.", "mm", "t_min"),
            Output("liquid_height", "Liquid above the lower edge of the course.", "m", "H"),
            Output("joint_efficiency", "Joint efficiency.", "1", "E"),
            Output("highest_level", "Liquid level at which this course needs 13 mm.", "m", "H_13"),
            Output("utilization", "Needed over given nominal thickness.", "percent", "η"),
        ),
        formulas=(
            "t = 4.9·D·(H − 0.3)·G/(E·145) + CA, D and H in m, t in mm, 145 MPa, G at least 1",
            "H = H_L − z, E = 0.85 with spot radiography, 0.70 without",
            "t_req = max(t, t_min) ≤ 13 mm",
            "t_min by diameter: 5 mm below 15 m, 6 mm below 36 m, 8 mm to 60 m, 10 mm above; 6 mm in the bottom course above 3.2 m",
            "H_13 = z + 0.3 + (13 − CA)·E·145/(4.9·D·G), η = t_req/t_n",
        ),
        assumptions=("Butt-welded shell. The stress counts 0.3 m above the lower edge of the course.",),
        limitations=(
            OTHER_EDITIONS,
            "Only where the purchaser asks for Appendix A, and for metal temperatures above −30 °C (−40 °C for killed fine-grain steel).",
            "Wind, vacuum, earthquake and inside pressure need their own checks.",
        ),
        sources=(
            api650(
                "A.1 to A.4 and 5.6.1.1",
                "Allowable stress, joint efficiency, thickness formula in SI units and the limit of 13 mm.",
            ),
        ),
        related=("mechanical/T-2001", "mechanical/T-2003", "mechanical/T-2009"),
        formula=_formula,
    )
)
