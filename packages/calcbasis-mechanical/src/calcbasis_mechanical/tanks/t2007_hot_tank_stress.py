"""mechanical/T-2007 — allowable stress and shell thickness of a hot tank."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CORROSION, DIAMETER, GRAVITY_INPUT, JOINT, OTHER_EDITIONS, api650, minimum_shell, positive

CALC_ID = "mechanical/T-2007"


def _formula(v, ctx):
    temperature, k, d = v["design_temperature"], v["reduction_factor"], v["diameter"]
    if temperature > 260.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: Appendix M of API 650 ends at 260 °C, not {temperature:g} °C.",
            hint="Hotter tanks need a design by agreement, with creep and cycles in mind.",
        )
    hot = temperature > 93.0 + 1e-9
    if not hot:
        k = 1.0
        ctx.warn("not_hot", "Up to 93 °C the allowable stress stays as it is. The reduction factor is not used.")
    if d > 61.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: API 650 does not allow the 1-foot method above a diameter of 61 m.",
            hint="Take the allowable stress for a smaller tank and use it in the variable-design-point method.",
        )
    by_yield = 2.0 / 3.0 * v["yield_strength"] * k
    stress = min(by_yield, v["design_stress"]) if hot else v["design_stress"]
    load = 4.9 * d * max(v["liquid_height"] - 0.3, 0.0)
    eff, allowance = v["joint_efficiency"], v["corrosion_allowance"]
    design = load * v["specific_gravity"] / (stress * eff) + allowance
    test = load / (v["test_stress"] * eff)
    least = minimum_shell(d, True)
    required = max(design, test, least)
    if hot and d > 30.0:
        ctx.warn("annular_plates", "Hot tanks above 30 m in diameter need butt-welded annular bottom plates.")
    return {
        "allowable_stress": stress,
        "yield_stress_limit": by_yield,
        "hot_yield": v["yield_strength"] * k,
        "small_tank_stress": 145.0 * k,
        "required_thickness": required,
        "design_thickness": design,
        "cold_thickness": max(load * v["specific_gravity"] / (v["design_stress"] * eff) + allowance, test, least),
        "test_thickness": test,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix M allowable stress of hot tanks",
        version="1.0.0",
        summary=(
            "Allowable stress and bottom course thickness of a storage tank that works above 93 °C and up to 260 °C, with the yield "
            "strength reduced for the temperature."
        ),
        keywords=(
            "heated tank allowable stress",
            "Appendix M elevated temperature",
            "asphalt tank shell",
            "hot oil storage tank",
            "yield strength reduction factor tank",
            "高温储罐",
            "沥青储罐壁厚",
            "热油储罐许用应力",
        ),
        inputs=(
            Param(
                "design_temperature",
                "Highest design temperature of the metal.",
                unit="degC",
                symbol="T",
                hard_min=-40.0,
            ),
            positive("yield_strength", "Smallest specified yield strength of the steel.", "MPa", "F_y"),
            positive(
                "reduction_factor",
                "Yield strength reduction factor of Table M-1a for the temperature and the steel; interpolate between lines.",
                None,
                "k",
                hard_max=1.0,
            ),
            positive("design_stress", "Allowable stress for the product at normal temperature.", "MPa", "S_d"),
            positive("test_stress", "Allowable stress for the hydrostatic test, at test temperature.", "MPa", "S_t"),
            DIAMETER,
            positive("liquid_height", "Liquid above the lower edge of the bottom course.", "m", "H"),
            GRAVITY_INPUT,
            CORROSION,
            JOINT,
        ),
        outputs=(
            Output("allowable_stress", "Allowable stress for the product at the design temperature.", "MPa", "S_T"),
            Output("required_thickness", "Smallest nominal thickness of the bottom course.", "mm", "t_req"),
            Output("design_thickness", "Thickness for the hot product, with corrosion allowance.", "mm", "t_d"),
            Output("test_thickness", "Thickness for the hydrostatic test.", "mm", "t_t"),
            Output("cold_thickness", "Needed thickness of the same tank at normal temperature.", "mm", "t_c"),
            Output("yield_stress_limit", "Two thirds of the reduced yield strength.", "MPa", "S_y"),
            Output("hot_yield", "Reduced yield strength, also for the roof plates.", "MPa", "F_yT"),
            Output("small_tank_stress", "Allowable stress for tanks after Appendix A.", "MPa", "S_A"),
        ),
        formulas=(
            "S_y = 2/3·F_y·k, F_yT = k·F_y, S_A = 145 MPa·k",
            "S_T = min(S_y, S_d) above 93 °C, S_T = S_d and k = 1 up to 93 °C",
            "t_d = 4.9·D·(H − 0.3)·G/(S_T·E) + CA, D and H in m, t in mm, S in MPa",
            "t_t = 4.9·D·(H − 0.3)/(S_t·E)",
            "t_req = max(t_d, t_t, t_min), t_c the same with S_d in place of S_T; t_min of API 650, 5.6.1.1",
        ),
        assumptions=("The hydrostatic test is made with cold water, so its stress is not reduced.",),
        limitations=(
            OTHER_EDITIONS,
            "Movement of the bottom joint by heating and filling cycles (M.4) and differences of temperature are not checked.",
            "The reduction factors have to be read from the standard. Stainless steel follows Appendix S.",
        ),
        sources=(
            api650(
                "M.1 to M.4.1, 5.6.1.1 and 5.6.3", "Range of temperature, reduced allowable stresses, 1-foot method."
            ),
        ),
        related=("mechanical/T-2001", "mechanical/T-1101", "mechanical/T-3001"),
        formula=_formula,
    )
)
