"""mechanical/T-2008 — shell course of an austenitic stainless steel tank (API 650, Appendix S)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    CORROSION,
    DIAMETER,
    GRAVITY_INPUT,
    OTHER_EDITIONS,
    api650,
    minimum_shell,
    positive,
)

CALC_ID = "mechanical/T-2008"
EFFICIENCIES = ("1.0", "0.85", "0.70")
PRODUCT_LIMIT, TEST_LIMIT = 160.0, 172.0  # MPa, S.3.1.3


def _formula(v, ctx):
    d, allowance, eff = v["diameter"], v["corrosion_allowance"], float(v["joint_efficiency"])
    if d > 60.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: Appendix S allows this formula up to a diameter of 60 m.",
            hint="Use the variable-design-point method for larger tanks.",
        )
    column = v["liquid_level"] - v["course_bottom"]
    test_column = (v["liquid_level"] if v["test_level"] is None else v["test_level"]) - v["course_bottom"]
    if column <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the course lies above the liquid level.",
            hint="course_bottom is the height of the lower edge of the course above the tank bottom.",
        )
    if v["yield_strength"] > v["cold_yield_strength"] * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the steel cannot be stronger hot than cold.",
            hint="yield_strength is the value at the design temperature, cold_yield_strength the value at 40 °C.",
        )
    design_stress = min(0.3 * v["tensile_strength"], 0.9 * v["yield_strength"])
    test_stress = 0.9 * v["cold_yield_strength"]
    load, test_load = (4.9 * d * max(h - 0.3, 0.0) for h in (column, test_column))
    load *= v["specific_gravity"]
    design = load / (design_stress * eff) + allowance
    test = test_load / (test_stress * eff)
    least = minimum_shell(d, False)
    required = max(design, test, least)
    result = {
        "required_thickness": required,
        "design_thickness": design,
        "test_thickness": test,
        "minimum_thickness": least,
        "design_stress": design_stress,
        "test_stress": test_stress,
        "governing": 1.0 + [design, test, least].index(required),
    }
    if v["nominal_thickness"] is not None:
        t = v["nominal_thickness"]
        if t <= allowance:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: nothing is left of the plate after corrosion.",
                hint="nominal_thickness includes the corrosion allowance.",
            )
        result |= {
            "utilization": 100.0 * required / t,
            "product_stress": load / (t - allowance),
            "water_stress": test_load / t,
        }
        if required > t * (1.0 + 1e-9):
            ctx.warn("too_thin", f"The course needs {required:.4g} mm.")
        if v["course_bottom"] == 0.0 and (
            result["product_stress"] > PRODUCT_LIMIT or result["water_stress"] > TEST_LIMIT
        ):
            ctx.warn("annular_plates_needed", "The bottom course is so highly stressed that annular plates are needed.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix S stainless steel tank shell",
        version="1.0.0",
        summary="Thickness of a shell course of an austenitic stainless steel storage tank by API 650, Appendix S, with the allowable stresses for product and water test from the strength of the steel.",
        keywords=(
            "API 650 Appendix S",
            "stainless steel storage tank shell thickness",
            "304L tank shell",
            "316L tank allowable stress",
            "不锈钢储罐壁厚",
            "附录 S 不锈钢储罐",
            "不锈钢罐许用应力",
        ),
        inputs=(
            DIAMETER,
            positive("liquid_level", "Design liquid level above the tank bottom.", "m", "H_L"),
            Param(
                "course_bottom",
                "Height of the lower edge of the course above the tank bottom.",
                unit="m",
                symbol="h_c",
                default=0.0,
                default_reason="the bottom course",
                hard_min=0.0,
            ),
            positive(
                "test_level", "Water level in the test. As liquid_level if not given.", "m", "H_t", required=False
            ),
            GRAVITY_INPUT,
            positive("yield_strength", "Yield strength at the design temperature, at least 40 °C.", "MPa", "Y"),
            positive("tensile_strength", "Tensile strength at the design temperature.", "MPa", "T"),
            positive("cold_yield_strength", "Minimum yield strength at 40 °C, for the water test.", "MPa", "Y_40"),
            Param(
                "joint_efficiency",
                "Joint efficiency of the vertical welds, from the extent of radiography.",
                kind="choice",
                choices=EFFICIENCIES,
                default="0.85",
                default_reason="the middle of the three values of Appendix S",
                symbol="E",
            ),
            CORROSION,
            positive("nominal_thickness", "Nominal thickness of the course to check.", "mm", "t_n", required=False),
        ),
        outputs=(
            Output("required_thickness", "Smallest nominal thickness.", "mm", "t_req"),
            Output("design_thickness", "Thickness for the product, with corrosion allowance.", "mm", "t_d"),
            Output("test_thickness", "Thickness for the water test.", "mm", "t_t"),
            Output("minimum_thickness", "Smallest nominal thickness for the diameter.", "mm", "t_min"),
            Output("design_stress", "Allowable stress for the product.", "MPa", "S_d"),
            Output("test_stress", "Allowable stress for the water test.", "MPa", "S_t"),
            Output("governing", "1 = product, 2 = water test, 3 = smallest thickness.", "1", "i"),
            Output("utilization", "Required over nominal thickness.", "percent", "η"),
            Output("product_stress", "Stress from the product in the corroded course.", "MPa", "σ_d"),
            Output("water_stress", "Stress in the water test.", "MPa", "σ_t"),
        ),
        formulas=(
            "S_d = min(0.3·T, 0.9·Y), S_t = 0.9·Y_40",
            "t_d = 4.9·D·(H − 0.3)·G/(S_d·E) + CA, H = H_L − h_c, D and H in m, t in mm, S in MPa",
            "t_t = 4.9·D·(H_w − 0.3)/(S_t·E), H_w = H_t − h_c",
            "t_req = max(t_d, t_t, t_min), η = t_req/t_n",
            "σ_d = 4.9·D·(H − 0.3)·G/(t_n − CA), σ_t = 4.9·D·(H_w − 0.3)/t_n",
        ),
        assumptions=(
            "The stress rule is that of the notes to Tables S-2a and S-2b. The tables themselves are rounded and can differ by 1 to 2 %.",
            "Annular plates are needed where the bottom course has more than 160 MPa from the product or 172 MPa in the water test (S.3.1.3).",
        ),
        limitations=(
            OTHER_EDITIONS,
            "For types 201-1, 201LN, 304, 304L, 316, 316L, 317 and 317L up to 260 °C. Duplex steels follow Appendix X.",
            "Use strength values of the same standard and year. For dual-certified steel take the grade that the purchaser names.",
            "0.9 of the yield strength leaves a permanent strain of about 0.1 %. Ask for a lower stress where that matters.",
            "Wind, vacuum and earthquake can ask for more thickness.",
        ),
        sources=(
            api650(
                "S.3.1.3, S.3.2 and notes to Table S-2a",
                "One-foot formula, stress rule and limits for stainless tanks.",
            ),
        ),
        related=("mechanical/T-2001", "mechanical/T-2004", "mechanical/T-3001", "mechanical/T-5206"),
        formula=_formula,
    )
)
