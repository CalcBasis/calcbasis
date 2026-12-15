"""mechanical/P-112 — specified strength of line pipe steel grades (API 5L / ISO 3183 designations)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-112"

API_5L = Source(
    title="API Specification 5L, Line Pipe (harmonised with ISO 3183; GB/T 9711 uses the same grades): "
    "tensile requirements for the pipe body, PSL 1 and PSL 2",
    license_status="method_cited",
    note="The values are held here as our own list, in SI units. They were read from a pipe supplier's "
    "public datasheet that tabulates the requirements (Octal Steel, 'API 5L pipe specification datasheet', "
    "read 2026-12-15), which does not name the edition; the layout matches the editions from the 44th "
    "onward, where the grade number after L is the specified minimum yield strength in MPa. The standard "
    "itself was not read. Older editions defined the grades in psi (X52 = 52 000 psi = 359 MPa), a few MPa "
    "lower than the values here, and some editions give 760 MPa as the maximum tensile strength of the PSL 2 "
    "grades up to X46 where this list has 655 MPa.",
    url="https://www.octalsteel.com/pdf/api-5l-pipe-specification-datasheet.pdf",
)

# grade: (ISO name, SMYS, SMTS) in MPa
PSL1 = {
    "A25": ("L175", 175.0, 310.0),
    "A": ("L210", 210.0, 335.0),
    "B": ("L245", 245.0, 415.0),
    "X42": ("L290", 290.0, 415.0),
    "X46": ("L320", 320.0, 435.0),
    "X52": ("L360", 360.0, 460.0),
    "X56": ("L390", 390.0, 490.0),
    "X60": ("L415", 415.0, 520.0),
    "X65": ("L450", 450.0, 535.0),
    "X70": ("L485", 485.0, 570.0),
}
# grade: (ISO name, SMYS, max yield, SMTS, max tensile, max yield ratio) in MPa
PSL2 = {
    "B": ("L245", 245.0, 450.0, 415.0, 655.0, 0.93),
    "X42": ("L290", 290.0, 495.0, 415.0, 655.0, 0.93),
    "X46": ("L320", 320.0, 525.0, 435.0, 655.0, 0.93),
    "X52": ("L360", 360.0, 530.0, 460.0, 760.0, 0.93),
    "X56": ("L390", 390.0, 545.0, 490.0, 760.0, 0.93),
    "X60": ("L415", 415.0, 565.0, 520.0, 760.0, 0.93),
    "X65": ("L450", 450.0, 600.0, 535.0, 760.0, 0.93),
    "X70": ("L485", 485.0, 635.0, 570.0, 760.0, 0.93),
    "X80": ("L555", 555.0, 705.0, 625.0, 825.0, 0.93),
    "X90": ("L625", 625.0, 775.0, 695.0, 915.0, None),
    "X100": ("L690", 690.0, 840.0, 760.0, 990.0, 0.97),
    "X120": ("L830", 830.0, 1050.0, 915.0, 1145.0, 0.99),
}
GRADES = ("A25", "A", "B", "X42", "X46", "X52", "X56", "X60", "X65", "X70", "X80", "X90", "X100", "X120")
LEVELS = ("psl1", "psl2")


def grade_strength(grade: str, level: str) -> dict:
    """Specified strengths in MPa; raises CalcError when the grade is not made at that level."""
    table = PSL1 if level == "psl1" else PSL2
    if grade not in table:
        other = "PSL 2" if level == "psl1" else "PSL 1"
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: grade {grade} is not listed at "
            f"{'PSL 1' if level == 'psl1' else 'PSL 2'}. No result is returned.",
            hint=f"Grades A25 and A exist only at PSL 1, and X80 and above only at PSL 2; ask for {other}.",
        )
    row = table[grade]
    if level == "psl1":
        return {"iso": row[0], "smys": row[1], "smts": row[2]}
    return {
        "iso": row[0],
        "smys": row[1],
        "max_yield": row[2],
        "smts": row[3],
        "max_tensile": row[4],
        "max_ratio": row[5],
    }


def _formula(v, ctx):
    data = grade_strength(v["grade"], v["product_level"])
    out = {
        "minimum_yield_strength": data["smys"],
        "minimum_tensile_strength": data["smts"],
        "specified_yield_ratio": data["smys"] / data["smts"],
    }
    ctx.warn(
        "iso_designation",
        f"Grade {v['grade']} is {data['iso']} in ISO 3183 and GB/T 9711; the number is the minimum yield strength "
        "in MPa.",
    )
    if v["product_level"] == "psl2":
        out["maximum_yield_strength"] = data["max_yield"]
        out["maximum_tensile_strength"] = data["max_tensile"]
        if data["max_ratio"] is not None:
            out["maximum_yield_ratio"] = data["max_ratio"]
        else:
            ctx.warn(
                "yield_ratio_by_delivery_condition",
                "For X90 the maximum yield to tensile ratio depends on the delivery condition (0.95 for "
                "thermomechanically rolled, 0.97 for quenched and tempered in the datasheet read); none is "
                "returned.",
            )
        if data["smys"] >= 625.0:
            ctx.warn(
                "proof_strength_basis",
                "For grades above X90 the yield strength is defined as the 0.2 % proof strength, not the "
                "strength at 0.5 % total extension.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Line pipe grade strength (API 5L, ISO 3183)",
        version="1.0.0",
        summary=(
            "Specified minimum yield strength (SMYS) and tensile strength (SMTS) of line pipe grades A25 to "
            "X120, with the PSL 2 upper limits on yield strength, tensile strength and yield to tensile ratio. "
            "The values feed the pipeline wall thickness and test pressure calculations."
        ),
        keywords=(
            "API 5L grades",
            "SMYS",
            "SMTS",
            "X52 yield strength",
            "X65",
            "L360",
            "ISO 3183",
            "GB/T 9711",
            "PSL2",
            "管线钢",
            "规定最小屈服强度",
        ),
        inputs=(
            Param(
                "grade",
                "Steel grade in the API designation: A25, A, B, X42 to X120. The ISO 3183 name (L245, L360 ...) "
                "is given in the note. No default.",
                kind="choice",
                choices=GRADES,
            ),
            Param(
                "product_level",
                "Product specification level: psl1 (minimum strengths only) or psl2 (also maximum strengths "
                "and mandatory toughness). No default, because the purchase order fixes it.",
                kind="choice",
                choices=LEVELS,
            ),
        ),
        outputs=(
            Output("minimum_yield_strength", "Specified minimum yield strength of the pipe body.", "MPa", "SMYS"),
            Output("minimum_tensile_strength", "Specified minimum tensile strength of the pipe body.", "MPa", "SMTS"),
            Output("maximum_yield_strength", "Maximum yield strength (PSL 2 only).", "MPa", "R_t,max"),
            Output("maximum_tensile_strength", "Maximum tensile strength (PSL 2 only).", "MPa", "R_m,max"),
            Output("maximum_yield_ratio", "Maximum permitted yield to tensile ratio (PSL 2 only).", "1", "Y/T_max"),
            Output(
                "specified_yield_ratio",
                "Ratio of the two specified minimums, SMYS/SMTS.",
                "1",
                "SMYS/SMTS",
                intermediate=True,
            ),
        ),
        formulas=("SMYS/SMTS = SMYS / SMTS",),
        assumptions=(
            "Values are for the pipe body of seamless and welded pipe at room temperature.",
            "The suffix for delivery condition (N, Q, M, R) and sour or offshore service does not change the "
            "strength values returned here.",
        ),
        limitations=(
            "Weld seam tensile strength, elongation, toughness and chemistry requirements are not included.",
            "The values were read from a supplier datasheet, not from the standard, and older editions differ "
            "by a few MPa; check the edition named in the purchase order for a final design.",
            "No temperature derating: pipeline codes apply their own factor above about 120 °C.",
        ),
        sources=(API_5L,),
        related=("mechanical/P-204", "mechanical/P-205", "mechanical/P-229", "mechanical/P-107"),
        formula=_formula,
    )
)
