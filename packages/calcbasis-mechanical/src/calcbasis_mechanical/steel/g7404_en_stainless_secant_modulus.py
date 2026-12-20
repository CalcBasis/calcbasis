"""mechanical/G-7404 — secant modulus of stainless steel for deflections, EN 1993-1-4 4.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7404"
# table 4.1: (longitudinal, transverse) exponent n
EXPONENT = {
    "1.4003": (7.0, 11.0),
    "1.4016": (6.0, 14.0),
    "1.4512": (9.0, 16.0),
    "1.4301": (6.0, 8.0),
    "1.4306": (6.0, 8.0),
    "1.4307": (6.0, 8.0),
    "1.4318": (6.0, 8.0),
    "1.4541": (6.0, 8.0),
    "1.4401": (7.0, 9.0),
    "1.4404": (7.0, 9.0),
    "1.4432": (7.0, 9.0),
    "1.4435": (7.0, 9.0),
    "1.4539": (7.0, 9.0),
    "1.4571": (7.0, 9.0),
    "1.4462": (5.0, 5.0),
    "1.4362": (5.0, 5.0),
}
GRADES = (*EXPONENT, "other")
DIRECTIONS = ("longitudinal", "transverse")
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_4 = Source(
    title="EN 1993-1-4, Eurocode 3: Design of steel structures — Part 1-4: Supplementary rules for stainless steels",
    publisher="CEN",
    license_status="method_cited",
    section="4.2(5) to (9), expressions (4.1) and (4.2), table 4.1; 2.1.3 (2006 edition)",
    note="E_s,ser = (E_s,1 + E_s,2)/2 (4.1), E_s,i = E/(1 + 0.002·(E/σ_i,Ed,ser)·(σ_i,Ed,ser/f_y)^n) (4.2), with "
    "σ_1 the stress in the tension flange and σ_2 in the compression flange. Table 4.1 gives n for the "
    "longitudinal and transverse directions: 1.4003 7/11, 1.4016 6/14, 1.4512 9/16, 1.4301, 1.4306, 1.4307, "
    "1.4318, 1.4541 6/8, 1.4401, 1.4404, 1.4432, 1.4435, 1.4539, 1.4571 7/9, 1.4462, 1.4362 5/5. Use the "
    "longitudinal value when the rolling direction is not known (4.2(5)). The minimum E_s,ser along the member "
    "may be used throughout (4.2(9)). Method cited; text not reproduced. Checked against a public copy of "
    "EN 1993-1-4:2006 (PDF pages 9, 12 and 13) on 2026-12-20.",
)


def secant(e: float, sigma: float, fy: float, n: float) -> float:
    """E_s,i by (4.2); E itself at zero stress."""
    s = abs(sigma)
    if s == 0.0:
        return e
    return e / (1.0 + 0.002 * e / s * (s / fy) ** n)


def _formula(v, ctx):
    grade, direction = v["grade"], v["direction"]
    if grade not in GRADES or direction not in DIRECTIONS:
        raise CalcError("invalid_value", "grade or direction is not one of the listed values.", hint="")
    if grade == "other":
        if v["exponent"] is None:
            raise CalcError(
                "missing_input",
                "Give the Ramberg-Osgood exponent n for a grade not in table 4.1.",
                hint="Annex C of EN 1993-1-4 gives a way to find n from test data.",
            )
        n = v["exponent"]
    else:
        n = EXPONENT[grade][DIRECTIONS.index(direction)]
        if v["exponent"] is not None:
            ctx.warn("exponent_ignored", "The grade is in table 4.1; its n is used and the given exponent ignored.")
    e, fy = v["elastic_modulus"], v["yield_strength"]
    s1, s2 = v["tension_stress"], v["compression_stress"]
    if max(abs(s1), abs(s2)) > fy:
        ctx.warn("above_yield", "A serviceability stress exceeds f_y; (4.2) is meant for stresses below f_y.")
    e1, e2 = secant(e, s1, fy, n), secant(e, s2, fy, n)
    es = 0.5 * (e1 + e2)
    return {"secant_modulus": es, "tension_secant_modulus": e1, "compression_secant_modulus": e2,
            "exponent": n, "stiffness_ratio": es / e}  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Secant modulus of stainless steel for deflections (EN 1993-1-4 4.2)",
        version="1.0.0",
        summary=(
            "Secant modulus E_s,ser of a stainless steel member at the serviceability stresses, by expressions "
            "(4.1) and (4.2) of EN 1993-1-4, with the exponent n of table 4.1 for the grade and rolling "
            "direction. Deflections worked out with E_s,ser instead of E allow for the non-linear stress-strain "
            "curve of stainless steel."
        ),
        keywords=(
            "EN 1993-1-4",
            "stainless steel",
            "secant modulus",
            "deflection",
            "serviceability",
            "Ramberg-Osgood",
            "nonlinear stress-strain",
            "1.4301",
            "1.4401",
            "1.4462",
            "duplex",
            "欧标",
            "不锈钢",
            "割线模量",
            "挠度",
            "正常使用极限状态",
        ),
        inputs=(
            Param(
                "grade",
                "Stainless steel grade (EN 10088 number) from table 4.1, or other.",
                kind="choice",
                choices=GRADES,
            ),
            Param(
                "direction",
                "Stress direction relative to the rolling direction.",
                kind="choice",
                choices=DIRECTIONS,
                default="longitudinal",
                default_reason="EN 1993-1-4 4.2(5): longitudinal when the rolling direction is not known",
            ),
            Param(
                "yield_strength",
                "0.2% proof strength f_y.",
                unit="MPa",
                symbol="f_y",
                soft_min=170.0,
                soft_max=650.0,
                range_reason="Table 2.1 of EN 1993-1-4 runs from about 180 to 480 MPa.",
                **_POS,
            ),
            Param(
                "tension_stress",
                "Serviceability stress σ_1,Ed,ser in the tension flange.",
                unit="MPa",
                symbol="σ_1,Ed,ser",
                hard_min=0.0,
            ),
            Param(
                "compression_stress",
                "Serviceability stress σ_2,Ed,ser in the compression flange (magnitude).",
                unit="MPa",
                symbol="σ_2,Ed,ser",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity E: 200000 austenitic and duplex, 195000 for 1.4539, "
                "1.4529, 1.4547, 220000 ferritic (2.1.3).",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="EN 1993-1-4 2.1.3 value for austenitic and duplex grades",
                **_POS,
            ),
            Param(
                "exponent",
                "Exponent n, only for grades not in table 4.1.",
                symbol="n",
                required=False,
                hard_min=1.0,
                soft_max=30.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("secant_modulus", "E_s,ser = (E_s,1 + E_s,2)/2.", "MPa", "E_s,ser"),
            Output("stiffness_ratio", "E_s,ser/E; deflections computed with E are divided by this ratio.", "1"),
            Output("tension_secant_modulus", "E_s,1 at σ_1.", "MPa", "E_s,1", intermediate=True),
            Output("compression_secant_modulus", "E_s,2 at σ_2.", "MPa", "E_s,2", intermediate=True),
            Output("exponent", "n from table 4.1.", "1", "n", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "E_s,i = E/(1 + 0.002·(E/σ_i,Ed,ser)·(σ_i,Ed,ser/f_y)^n)   (4.2)",
            "E_s,ser = (E_s,1 + E_s,2)/2   (4.1)",
            "n from table 4.1 for the grade and rolling direction",
        ),
        assumptions=("Stresses are the maximum serviceability stresses in the member (4.2(9)).",),
        limitations=(
            "Effective widths for class 4 sections (4.2(3)) and shear lag (4.2(4)) are left to the user.",
            "Annex C stress-strain curves for annealed material are not reproduced.",
        ),
        sources=(EN_1993_1_4,),
        related=("mechanical/G-7402", "mechanical/G-7403"),
        formula=_formula,
    )
)
