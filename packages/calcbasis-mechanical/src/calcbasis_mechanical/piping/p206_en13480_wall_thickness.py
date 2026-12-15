"""mechanical/P-206 — EN 13480-3 wall thickness of straight pipe under internal pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import OUTSIDE_DIAMETER

CALC_ID = "mechanical/P-206"

EN13480 = Source(
    title="EN 13480-3, Metallic industrial piping, Part 3: Design and calculation, clause 6.1 (straight pipes) "
    "and clause 4.3 (thicknesses and allowances)",
    license_status="method_cited",
    note="e = p_c·D_o/(2·f·z + p_c) for D_o/D_i ≤ 1.7; e = (D_o/2)·(1 − √((f·z − p_c)/(f·z + p_c))) for "
    "D_o/D_i > 1.7; ordered thickness covers e plus corrosion allowance c_0, the negative thickness tolerance "
    "c_1 and the thinning allowance c_2. The standard was not read: the equations are restated from general "
    "knowledge of it. The thin-wall equation matches the form quoted in a public engineering forum thread on "
    "this clause; the thick-wall equation and the 1.7 limit were not checked against any source.",
    url="https://eng-tips.com/threads/pipe-minimum-wall-thickness-calculation-using-en-13480-part-3.527481",
)


def required_thickness(p: float, d_o: float, fz: float) -> tuple[float, float, bool]:
    """Thickness e, the ratio D_o/D_i it gives, and whether the thick-wall equation was used."""
    e = p * d_o / (2.0 * fz + p)
    ratio = d_o / (d_o - 2.0 * e)
    if ratio <= 1.7:
        return e, ratio, False
    e = 0.5 * d_o * (1.0 - math.sqrt((fz - p) / (fz + p)))
    return e, d_o / (d_o - 2.0 * e), True


def _formula(v, ctx):
    p, d_o, fz = v["calculation_pressure"], v["outside_diameter"], v["design_stress"] * v["joint_coefficient"]
    if p >= fz:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the calculation pressure ({p:g} MPa) is not below "
            f"f·z ({fz:g} MPa). No result is returned.",
            hint="Check the units of the pressure and the design stress; both are in MPa.",
        )
    e, ratio, thick = required_thickness(p, d_o, fz)
    if thick:
        ctx.warn(
            "thick_wall_equation",
            f"D_o/D_i = {ratio:.3f} is above 1.7, so the thick-wall equation was used.",
        )
    minimum = e + v["corrosion_allowance"] + v["thinning_allowance"]
    return {
        "required_thickness": e,
        "minimum_thickness": minimum,
        "ordered_thickness": minimum / (1.0 - v["negative_tolerance"]),
        "diameter_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="EN 13480-3 straight pipe wall thickness for internal pressure",
        version="1.0.0",
        summary=(
            "Wall thickness of straight pipe under internal pressure by EN 13480-3 clause 6.1: the required "
            "thickness e from the calculation pressure, design stress and joint coefficient, then the minimum "
            "ordered thickness once corrosion, thinning and the negative thickness tolerance are added."
        ),
        keywords=(
            "EN 13480-3 wall thickness",
            "European piping code thickness",
            "joint coefficient z",
            "ordered thickness tolerance",
            "PED piping design",
            "欧标管道壁厚",
            "EN 13480 直管壁厚",
            "焊缝系数 z",
        ),
        inputs=(
            Param(
                "calculation_pressure",
                "Calculation pressure p_c (internal, gauge).",
                unit="MPa",
                symbol="p_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            OUTSIDE_DIAMETER,
            Param(
                "design_stress",
                "Design stress f of the material at the calculation temperature (EN 13480-3 clause 5). No default.",
                unit="MPa",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joint_coefficient",
                "Joint coefficient z of the longitudinal or spiral weld: 1 for seamless pipe and for welds "
                "fully tested, 0.85 with random testing, 0.7 with visual inspection only. No default.",
                symbol="z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "corrosion_allowance",
                "Corrosion or erosion allowance c_0. Give 0 if there is none; there is no default.",
                unit="mm",
                symbol="c_0",
                hard_min=0.0,
            ),
            Param(
                "negative_tolerance",
                "Negative tolerance on wall thickness from the pipe standard, as a fraction of the ordered "
                "thickness (for example 0.125 for −12.5 %). Give 0 if the ordered thickness is a guaranteed "
                "minimum; there is no default.",
                symbol="c_1/e_ord",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "thinning_allowance",
                "Allowance c_2 for thinning during manufacture, such as bending or threading.",
                unit="mm",
                symbol="c_2",
                default=0.0,
                default_reason="straight pipe is not thinned by forming; give the value for bent or threaded pipe",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("required_thickness", "Thickness required for pressure, without allowances.", "mm", "e"),
            Output(
                "minimum_thickness",
                "Required thickness plus corrosion and thinning allowances; the wall must not be thinner.",
                "mm",
                "e_min",
            ),
            Output(
                "ordered_thickness",
                "Smallest ordered (nominal) thickness that still meets the minimum at the negative tolerance.",
                "mm",
                "e_ord",
            ),
            Output("diameter_ratio", "D_o/D_i at the required thickness.", "1", "D_o/D_i", intermediate=True),
        ),
        formulas=(
            "e = p_c·D_o/(2·f·z + p_c)   (D_o/D_i ≤ 1.7)",
            "e = (D_o/2)·(1 − √((f·z − p_c)/(f·z + p_c)))   (D_o/D_i > 1.7)",
            "e_min = e + c_0 + c_2",
            "e_ord = e_min/(1 − c_1/e_ord)",
        ),
        assumptions=(
            "Internal pressure only; other loads are checked separately (flexibility, sustained loads).",
            "The design stress already reflects the calculation temperature and, where relevant, creep.",
        ),
        limitations=(
            "Does not derive the design stress f; clause 5 of the standard gives it from the material properties.",
            "Bends, branches and other components have their own rules.",
            "An absolute tolerance in millimetres can be entered by converting it to a fraction of the "
            "expected ordered thickness and checking the result.",
        ),
        sources=(EN13480,),
        related=("mechanical/P-201", "mechanical/P-207", "mechanical/P-209", "mechanical/P-101"),
        formula=_formula,
    )
)
