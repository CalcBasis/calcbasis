"""mechanical/V-1003 — from required thickness to nominal and effective thickness of a vessel component."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1003"

DEFINITIONS = Source(
    title="GB/T 150.1 Pressure vessels, Part 1: General requirements, clause 3 (thickness definitions) and 5.3.6 "
    "(thickness additions; 4.3.6 in the 2011 edition); ASME Section VIII Division 1, UG-16 and UG-25; EN 13445-3, 5.2",
    license_status="method_cited",
    note="The chain of definitions is common to the vessel codes: required (calculation) thickness from the "
    "strength formula; design thickness = required thickness + corrosion allowance; nominal thickness = design "
    "thickness + plate undertolerance (+ forming allowance), rounded up to an available plate thickness; "
    "effective thickness = nominal thickness less corrosion allowance and undertolerance. Restated in own "
    "words. On 2026-12-17 the four definitions and C = C1 + C2 were checked against clauses 3.1.10 to 3.1.13 "
    "and 4.3.6 of GB 150.1-2011 in the public copy at law.resource.org, and against clauses 3.1.10 to 3.1.13 "
    "and 5.3.6.1 of GB/T 150.1-2024, which read the same; the ASME and EN clauses were not read. Taking the forming allowance off the effective thickness is this calculation's "
    "own, conservative, convention.",
    url="https://law.resource.org/pub/cn/ibr/gb.150.1.c.2011.pdf",
)


def _formula(v, ctx):
    required, c2, c1 = v["required_thickness"], v["corrosion_allowance"], v["plate_undertolerance"]
    forming = v["forming_allowance"] or 0.0
    design = required + c2
    minimum = design + c1 + forming
    out = {"design_thickness": design, "minimum_nominal_thickness": minimum}
    nominal, step = v["nominal_thickness"], v["rounding_increment"]
    if nominal is not None and step is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give nominal_thickness to check a plate, or rounding_increment to choose one, not both.",
            hint="Leave one of the two out.",
        )
    if nominal is None and step is not None:
        nominal = math.ceil(minimum / step - 1e-9) * step
    if nominal is None:
        return out
    effective = nominal - c1 - c2 - forming
    if effective <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the additions use up the whole nominal thickness of {nominal:g} mm.",
            hint="Check the nominal thickness, the corrosion allowance and the undertolerance.",
        )
    out.update(nominal_thickness_result=nominal, effective_thickness=effective, thickness_margin=effective - required)
    if effective < required * (1 - 1e-12):
        ctx.warn(
            "nominal_too_thin",
            f"The effective thickness of {effective:.4g} mm is below the required {required:.4g} mm: the nominal "
            f"thickness must be at least {minimum:.4g} mm.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Design, nominal and effective thickness of a vessel component",
        version="1.0.1",
        summary=(
            "From the required thickness of a strength formula to the plate to order and back: design "
            "thickness with corrosion allowance, minimum nominal thickness with plate undertolerance and "
            "forming allowance, rounding to an available plate, and the effective thickness left for the "
            "strength check."
        ),
        keywords=(
            "nominal thickness",
            "design thickness",
            "effective thickness",
            "corrosion allowance",
            "plate undertolerance",
            "mill tolerance",
            "forming allowance",
            "名义厚度",
            "设计厚度",
            "有效厚度",
            "计算厚度",
            "腐蚀裕量",
            "钢板负偏差",
            "厚度附加量",
        ),
        inputs=(
            Param(
                "required_thickness",
                "Required (calculation) thickness from the strength formula, without any allowance.",
                unit="mm",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "corrosion_allowance",
                "Corrosion (and erosion) allowance over the design life; 0 when none is needed.",
                unit="mm",
                symbol="C_2",
                hard_min=0.0,
            ),
            Param(
                "plate_undertolerance",
                "Amount by which the delivered plate may be thinner than ordered, from the material standard; 0 "
                "when the plate is ordered to a minimum thickness.",
                unit="mm",
                symbol="C_1",
                hard_min=0.0,
            ),
            Param(
                "forming_allowance",
                "Thinning expected in forming a head or a bend, to be made up by a thicker plate. Optional: left "
                "out, none is added.",
                unit="mm",
                symbol="C_3",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "nominal_thickness",
                "Nominal (ordered) thickness to check. Optional: give this or rounding_increment, or neither to "
                "get only the minimum.",
                unit="mm",
                symbol="δ_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rounding_increment",
                "Step of the available plate thicknesses, to round the minimum up to the next one (for example "
                "1 or 2 mm). Optional.",
                unit="mm",
                symbol="Δ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_thickness", "Required thickness plus corrosion allowance.", "mm", "δ_d"),
            Output(
                "minimum_nominal_thickness",
                "Smallest nominal thickness that covers the design thickness, the undertolerance and the "
                "forming allowance, before rounding.",
                "mm",
                "δ_min",
            ),
            Output(
                "nominal_thickness_result",
                "Nominal thickness: the one given, or the minimum rounded up to the increment.",
                "mm",
                "δ_n",
            ),
            Output(
                "effective_thickness",
                "Nominal thickness less undertolerance, corrosion allowance and forming allowance: the "
                "thickness the strength check may count on at the end of life.",
                "mm",
                "δ_e",
            ),
            Output("thickness_margin", "Effective thickness less required thickness.", "mm", "δ_m"),
        ),
        formulas=(
            "δ_d = δ + C_2",
            "δ_min = δ_d + C_1 + C_3",
            "δ_n = Δ·⌈δ_min/Δ⌉   (or as given)",
            "δ_e = δ_n − C_1 − C_2 − C_3",
        ),
        assumptions=(
            "The undertolerance is an absolute value in mm; for a percentage tolerance (pipe, 12.5 %) enter the "
            "percentage of the nominal thickness in mm.",
            "The forming allowance is taken as lost: the formed part is counted at the plate thickness less "
            "this allowance.",
        ),
        limitations=(
            "The minimum thickness rules of the codes, independent of pressure, are not checked here.",
            "Some codes allow a small undertolerance to be ignored; that choice is the user's, by entering 0.",
        ),
        sources=(DEFINITIONS,),
        formula=_formula,
    )
)
