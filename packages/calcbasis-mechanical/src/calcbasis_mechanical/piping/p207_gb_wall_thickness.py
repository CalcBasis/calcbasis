"""mechanical/P-207 — GB/T 20801.3 and GB 50316 wall thickness of straight pipe under internal pressure."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import ALLOWANCES, COEFFICIENT_Y, OUTSIDE_DIAMETER, PRESSURE, thin_wall_checks

CALC_ID = "mechanical/P-207"

GB_PIPING = Source(
    title="GB/T 20801.3, Pressure piping code — Industrial piping — Part 3: Design and calculation, clause 6 "
    "(straight pipe under internal pressure); GB 50316, Design code for industrial metallic piping, clause 6.2",
    license_status="method_cited",
    note="t = P·D/(2·(S·Φ·W + P·Y)) for t < D/6 (GB 50316 writes it as t_s = P·D_o/(2·([σ]^t·E_j + P·Y))), with "
    "the design thickness t_d = t + C. Neither standard was read: the equation is restated from general "
    "knowledge and has the same form as ASME B31.3 para. 304.1.2, on which these clauses are modelled. Symbols, "
    "the D/6 limit and the default Y = 0.4 should be confirmed against the edition in force.",
)


def _formula(v, ctx):
    p, od, s, phi = v["design_pressure"], v["outside_diameter"], v["allowable_stress"], v["weld_joint_factor"]
    t = p * od / (2.0 * (s * phi * v["weld_strength_reduction"] + p * v["coefficient_y"]))
    thin_wall_checks(t, od, p, s, phi, CALC_ID, ctx)
    design = t + v["allowances"]
    return {
        "calculated_thickness": t,
        "design_thickness": design,
        "minimum_nominal_thickness": design / (1.0 - v["negative_tolerance"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="GB/T 20801.3 and GB 50316 straight pipe wall thickness for internal pressure",
        version="1.0.0",
        summary=(
            "Wall thickness of straight pipe under internal pressure in the form used by the Chinese "
            "industrial piping codes GB/T 20801.3 and GB 50316: calculated thickness t = P·D/(2·(S·Φ·W + P·Y)), "
            "design thickness with allowances, and the nominal thickness once the negative tolerance is "
            "allowed for."
        ),
        keywords=(
            "GB/T 20801 wall thickness",
            "GB 50316 pipe thickness",
            "Chinese piping code",
            "weld joint factor",
            "国标直管壁厚",
            "工业管道壁厚计算",
            "计算厚度 设计厚度 名义厚度",
            "焊接接头系数",
        ),
        inputs=(
            PRESSURE,
            OUTSIDE_DIAMETER,
            Param(
                "allowable_stress",
                "Allowable stress S (GB 50316: [σ]^t) of the material at the design temperature, from the "
                "code's table. No default.",
                unit="MPa",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "weld_joint_factor",
                "Weld joint factor Φ (GB 50316: E_j): 1.0 for seamless pipe, lower for welded pipe according "
                "to the weld type and extent of examination, from the code's table. No default.",
                symbol="Φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "weld_strength_reduction",
                "Weld strength reduction factor W for high-temperature service.",
                symbol="W",
                default=1.0,
                default_reason="W is 1.0 below the creep range; take it from the code for hotter service",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            COEFFICIENT_Y,
            ALLOWANCES,
            Param(
                "negative_tolerance",
                "Negative tolerance on wall thickness from the pipe product standard, as a fraction of the "
                "nominal thickness (for example 0.125 for −12.5 %). Give 0 if none applies; there is no "
                "default.",
                symbol="u",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("calculated_thickness", "Thickness required for pressure (计算厚度).", "mm", "t"),
            Output("design_thickness", "Calculated thickness plus allowances (设计厚度).", "mm", "t_d"),
            Output(
                "minimum_nominal_thickness",
                "Smallest nominal thickness (名义厚度) that keeps the design thickness at the negative tolerance.",
                "mm",
                "t_n",
            ),
        ),
        formulas=(
            "t = P·D/(2·(S·Φ·W + P·Y))",
            "t_d = t + C",
            "t_n ≥ t_d/(1 − u)",
        ),
        assumptions=(
            "Internal pressure only, t < D/6.",
            "Y = 0.4 unless a temperature-dependent value from the code is given.",
        ),
        limitations=(
            "For t ≥ D/6 no result is returned; the codes treat thick-walled pipe separately.",
            "Does not look up the allowable stress or the weld joint factor.",
            "Has the same mathematical form as mechanical/P-201 (ASME B31.3); the inputs and terms follow the "
            "Chinese codes.",
        ),
        sources=(GB_PIPING,),
        related=("mechanical/P-201", "mechanical/P-206", "mechanical/P-227"),
        formula=_formula,
    )
)
