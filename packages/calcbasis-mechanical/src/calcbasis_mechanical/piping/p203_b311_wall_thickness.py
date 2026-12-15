"""mechanical/P-203 — ASME B31.1 power piping, straight pipe wall thickness for internal pressure."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import MILL_TOLERANCE, PRESSURE, WELD_REDUCTION

CALC_ID = "mechanical/P-203"

B311_104 = Source(
    title="ASME B31.1, Power Piping, para. 104.1.2, straight pipe under internal pressure",
    license_status="method_cited",
    note="t_m = P·D_o/(2·(S·E·W + P·y)) + A, and the equivalent form on the inside diameter, "
    "t_m = (P·d + 2·S·E·W·A + 2·y·P·A)/(2·(S·E·W + P·y − P)). y is 0.4 for ferritic steels up to 482 °C and "
    "austenitic steels up to 566 °C and rises above that; for D_o/t_m < 6, y = d/(d + D_o). Equations restated "
    "from general knowledge of the code, not read against the current edition.",
)


def _formula(v, ctx):
    p, sew = v["design_pressure"], v["allowable_stress_se"] * v["weld_strength_reduction"]
    y, a = v["coefficient_y"], v["additional_thickness"]
    od, bore = v["outside_diameter"], v["inside_diameter"]
    if (od is None) == (bore is None):
        raise CalcError(
            "missing_input" if od is None else "invalid_value",
            f"{CALC_ID}: give either outside_diameter or inside_diameter, "
            + ("neither was given." if od is None else "not both."),
            hint="Pipe ordered to nominal size has a fixed outside diameter; pipe ordered to a minimum bore "
            "has a fixed inside diameter.",
        )
    if od is not None:
        tm = p * od / (2.0 * (sew + p * y)) + a
    else:
        denominator = 2.0 * (sew + p * y - p)
        if denominator <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the pressure is too high for the allowable stress "
                "(S·E·W + P·y − P is not positive), so no finite wall satisfies the equation. No result is "
                "returned.",
                hint="Check the pressure and stress units.",
            )
        tm = (p * bore + 2.0 * sew * a + 2.0 * y * p * a) / denominator
        od = bore + 2.0 * tm
    if od / tm < 6.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: D_o/t_m = {od / tm:.2f} is below 6, where y is no "
            "longer the tabulated value and the thin-wall equation loses accuracy. No result is returned.",
            hint="For D_o/t_m < 6 the code sets y = d/(d + D_o); see mechanical/P-209 for thick-wall stresses.",
        )
    return {
        "minimum_required_thickness": tm,
        "minimum_nominal_thickness": tm / (1.0 - v["mill_tolerance"]),
        "outside_diameter": od,
    }


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.1 straight pipe wall thickness for internal pressure",
        version="1.0.0",
        summary=(
            "Minimum wall thickness of straight power piping under internal pressure by ASME B31.1, "
            "t_m = P·D_o/(2·(S·E·W + P·y)) + A, on the outside diameter or on the inside diameter for pipe "
            "ordered to a minimum bore. Also gives the nominal wall to order after the mill under-tolerance."
        ),
        keywords=(
            "B31.1 wall thickness",
            "power piping wall thickness",
            "steam pipe wall thickness",
            "boiler external piping thickness",
            "104.1.2",
            "动力管道壁厚",
            "蒸汽管道壁厚计算",
        ),
        inputs=(
            PRESSURE,
            Param(
                "allowable_stress_se",
                "Allowable stress at design temperature from the B31.1 stress tables. Those tables list the "
                "product S·E (or S·F for castings), with the joint efficiency already included. No default.",
                unit="MPa",
                symbol="SE",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "additional_thickness",
                "Additional thickness A: corrosion and erosion allowance, thread or groove depth, and any "
                "thickness for mechanical strength. Give 0 if there is none; there is no default.",
                unit="mm",
                symbol="A",
                hard_min=0.0,
            ),
            Param(
                "outside_diameter",
                "Outside diameter of the pipe. Give this or inside_diameter.",
                unit="mm",
                symbol="D_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_diameter",
                "Inside diameter, for pipe ordered to a minimum bore. Use the largest bore the purchase "
                "specification allows.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            WELD_REDUCTION,
            Param(
                "coefficient_y",
                "Coefficient y.",
                symbol="y",
                default=0.4,
                default_reason="0.4 holds for ferritic steels up to 482 °C and austenitic steels up to 566 °C; "
                "the temperature steps above that match mechanical/P-126",
                hard_min=0.0,
                hard_max=1.0,
            ),
            MILL_TOLERANCE,
        ),
        outputs=(
            Output("minimum_required_thickness", "Minimum required wall thickness, allowance included.", "mm", "t_m"),
            Output(
                "minimum_nominal_thickness",
                "Smallest nominal wall whose minimum, after the mill under-tolerance, is still t_m.",
                "mm",
                "T_min",
            ),
            Output(
                "outside_diameter",
                "Outside diameter: as given, or d + 2·t_m when the inside diameter was given.",
                "mm",
                "D_o",
                intermediate=True,
            ),
        ),
        formulas=(
            "t_m = P·D_o/(2·(SE·W + P·y)) + A",
            "t_m = (P·d + 2·SE·W·A + 2·y·P·A)/(2·(SE·W + P·y − P))",
            "T_min = t_m/(1 − u)",
        ),
        assumptions=(
            "Internal pressure only, D_o/t_m of 6 or more.",
            "The stress value is the tabulated S·E; do not multiply by a joint efficiency again.",
        ),
        limitations=(
            "Does not cover external pressure, bends (which need more wall on the intrados), branches or "
            "the minimum thicknesses the code sets for threaded and small-bore pipe.",
            "Boiler external piping has extra rules from ASME Section I that are not checked.",
            "Equations restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B311_104,),
        related=("mechanical/P-201", "mechanical/P-126", "mechanical/P-101"),
        formula=_formula,
    )
)
