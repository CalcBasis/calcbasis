"""mechanical/B-104 — strength of common inch bolt grades (SAE J429, ASTM A307, F3125, A193 B7)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/B-104"

INCH_GRADES = Source(
    title="SAE J429 (grades 2, 5, 8); ASTM A307 grade A; ASTM F3125 (grades A325 and A490); ASTM A193 grade B7",
    publisher="SAE International; ASTM International",
    license_status="method_cited",
    note="Minimum proof stress, yield strength and tensile strength by diameter range entered as data in our "
    "own layout. Compared with the Fastenal reference Mechanical Properties of Inch Fasteners (2016). Not "
    "found there and so not compared with a public source: the proof stress of grade 2 and the larger "
    "diameter range of grades 2 and 5; the calculation warns when they are used.",
)

# grade: list of (largest diameter in inch, proof, yield, tensile [ksi], compared with a public source)
GRADES: dict[str, tuple[tuple[float, float | None, float | None, float, bool], ...]] = {
    "SAE_J429_grade_2": ((0.75, 55.0, 57.0, 74.0, False), (1.5, 33.0, 36.0, 60.0, False)),
    "SAE_J429_grade_5": ((1.0, 85.0, 92.0, 120.0, True), (1.5, 74.0, 81.0, 105.0, False)),
    "SAE_J429_grade_8": ((1.5, 120.0, 130.0, 150.0, True),),
    "ASTM_A307_grade_A": ((4.0, None, None, 60.0, True),),
    "ASTM_F3125_A325": ((1.5, 85.0, 92.0, 120.0, True),),
    "ASTM_F3125_A490": ((1.5, 120.0, 130.0, 150.0, True),),
    "ASTM_A193_B7": ((2.5, None, 105.0, 125.0, True), (4.0, None, 95.0, 115.0, True), (7.0, None, 75.0, 100.0, True)),
}
SMALLEST = {"ASTM_F3125_A325": 0.5, "ASTM_F3125_A490": 0.5}


def _formula(v, ctx):
    grade = v["grade"]
    d = v["diameter"]
    lo = SMALLEST.get(grade, 0.25)
    if d < lo - 1e-9 or d > GRADES[grade][-1][0] + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {grade} covers diameters from {lo:g} to {GRADES[grade][-1][0]:g} in; {d:g} in is outside.",
            hint="Pick a grade that covers the diameter, or take the values from the specification.",
        )
    _, proof, yld, tensile, checked = next(r for r in GRADES[grade] if d <= r[0] + 1e-9)
    if not checked:
        ctx.warn(
            "not_compared_with_source",
            "The values for this grade and diameter range were not compared with a public source.",
        )
    if grade == "ASTM_A307_grade_A":
        ctx.warn("tensile_only", "A307 grade A specifies only a minimum tensile strength (no proof or yield).")
    out = {"tensile_strength": tensile}
    if proof is not None:
        out["proof_stress"] = proof
    if yld is not None:
        out["yield_strength"] = yld
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Inch bolt grades: proof, yield and tensile strength",
        version="1.0.0",
        summary=(
            "Gives the minimum proof stress, yield strength and tensile strength of a common inch bolt grade "
            "for a diameter: SAE J429 grades 2, 5 and 8, ASTM A307 grade A, ASTM F3125 grades A325 and A490 "
            "(structural bolts) and ASTM A193 B7 (high temperature studs). Values in ksi; ask for MPa if "
            "needed. Loads follow with the stress area of mechanical/B-15."
        ),
        keywords=(
            "SAE J429",
            "grade 5",
            "grade 8",
            "A325",
            "A490",
            "F3125",
            "A193 B7",
            "A307",
            "proof load",
            "英制螺栓",
            "螺栓等级",
        ),
        inputs=(
            Param(
                "grade",
                "Bolt grade.",
                kind="choice",
                choices=tuple(GRADES),
            ),
            Param(
                "diameter",
                "Nominal bolt diameter.",
                unit="inch",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("proof_stress", "Minimum proof stress.", "ksi", "S_p"),
            Output("yield_strength", "Minimum yield strength (0.2 % offset).", "ksi", "S_y"),
            Output("tensile_strength", "Minimum tensile strength.", "ksi", "S_u"),
        ),
        formulas=("table look-up by grade and diameter range",),
        assumptions=("Room temperature properties of full-size bolts.",),
        limitations=(
            "A490 also has a maximum tensile strength (173 ksi) and must not be galvanized; A193 B7 values are "
            "for the bolting material, its elevated temperature allowables come from the pressure code.",
            "Grade 2 proof stress and the larger diameter range of grades 2 and 5 were not compared with a public "
            "source.",
        ),
        sources=(INCH_GRADES,),
        related=("mechanical/B-15", "mechanical/B-22", "mechanical/B-56", "mechanical/B-103"),
        formula=_formula,
    )
)
