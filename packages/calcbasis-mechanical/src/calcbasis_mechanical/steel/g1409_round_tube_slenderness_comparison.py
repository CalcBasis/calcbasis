"""mechanical/G-1409 — diameter-to-thickness limits of circular tubes, AISC 360, EN 1993-1-1 and GB 50017 side by side."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1401_aisc_compression_slenderness import COEFFICIENTS as AISC_COMPRESSION
from .g1402_aisc_flexure_slenderness import COEFFICIENTS as AISC_FLEXURE
from .g1403_en_section_classification import LIMITS as EN_LIMITS
from .g1405_gb_section_grade import LIMITS as GB_LIMITS
from .g1406_gb_compression_plate_slenderness import basic_limit as gb_compression_limit

CALC_ID = "mechanical/G-1409"

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, table B4.1a and table B4.1b "
    "(round HSS), and section F8",
    publisher="AISC",
    license_status="method_cited",
    section="Table B4.1a case 9, table B4.1b case 20, F8",
    note="Round HSS D/t: axial compression λ_r = 0.11·E/F_y; flexure λ_p = 0.07·E/F_y, λ_r = 0.31·E/F_y; "
    "section F8 applies to D/t < 0.45·E/F_y. Method cited; text not reproduced. Checked against the "
    "text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)
EN = Source(
    title="EN 1993-1-1, Eurocode 3: Design of steel structures — General rules and rules for buildings, table 5.2 "
    "(sheet 3 of 3, tubular sections)",
    publisher="CEN",
    license_status="method_cited",
    section="Table 5.2 sheet 3 (2005 edition)",
    note="Section in bending and/or compression: class 1 d/t ≤ 50·ε², class 2 ≤ 70·ε², class 3 ≤ 90·ε², with "
    "ε = √(235/f_y); for d/t > 90·ε² see EN 1993-1-6. Method cited; text not reproduced. Checked against a "
    "public copy of EN 1993-1-1:2005 (PDF page 46) on 2026-12-20.",
)
GB = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Table 3.5.1 (circular tube), 7.3.1 and 13.1.2",
    note="Grades S1 to S4 of a circular tube in a member under bending: D/t ≤ 50, 70, 90 and 100 times ε_k²; "
    "axial compression members and tubular joints: D/t ≤ 100·ε_k², with ε_k = √(235/f_y). Method cited; text "
    "not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-20.",
)


def _grade(ratio: float, limits: tuple[float, ...]) -> int:
    for n, bound in enumerate(limits, start=1):
        if ratio <= bound:
            return n
    return len(limits) + 1


def _formula(v, ctx):
    d, t, fy, e = v["diameter"], v["thickness"], v["yield_strength"], v["elastic_modulus"]
    if 2.0 * t >= d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a wall of {t:g} mm leaves no bore in a tube of {d:g} mm. No result is returned.",
            hint="Check the outside diameter and the wall thickness.",
        )
    ratio = d / t
    eps2 = 235.0 / fy
    aisc_comp = AISC_COMPRESSION["round_hss"] * e / fy
    cp, cr = AISC_FLEXURE["round_hss"]
    aisc_p, aisc_r, aisc_max = cp * e / fy, cr * e / fy, 0.45 * e / fy
    en = tuple(k * eps2 for k in EN_LIMITS["tube"])
    gb = tuple(k * eps2 for k in GB_LIMITS["tube"][0])
    gb_comp = gb_compression_limit("round_tube", None, math.sqrt(eps2))
    out = {
        "diameter_to_thickness": ratio,
        "aisc_compression_limit": aisc_comp,
        "aisc_compact_limit": aisc_p,
        "aisc_noncompact_limit": aisc_r,
        "aisc_flexure_maximum": aisc_max,
        "en_class1_limit": en[0],
        "en_class2_limit": en[1],
        "en_class3_limit": en[2],
        "gb_s1_limit": gb[0],
        "gb_s2_limit": gb[1],
        "gb_s3_limit": gb[2],
        "gb_s4_limit": gb[3],
        "gb_compression_limit": gb_comp,
        "aisc_compression_class": 1.0 if ratio <= aisc_comp else 2.0,
        "aisc_flexure_class": float(_grade(ratio, (aisc_p, aisc_r))),
        "en_class": float(_grade(ratio, en)),
        "gb_grade": float(_grade(ratio, gb)),
        "gb_compression_ratio": ratio / gb_comp,
    }
    if ratio >= aisc_max:
        ctx.warn(
            "aisc_f8_not_applicable",
            f"D/t = {ratio:.1f} is not below 0.45·E/F_y = {aisc_max:.1f}; AISC 360 section F8 does not cover it.",
        )
    if ratio > en[2]:
        ctx.warn("en_shell_rules", "d/t is above 90·ε²: EN 1993-1-1 sends the tube to the shell rules of EN 1993-1-6.")
    if ratio > gb_comp:
        ctx.warn(
            "gb_limit_exceeded",
            f"D/t = {ratio:.1f} is above 100·ε_k² = {gb_comp:.1f}, the GB 50017 limit for compression members.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Diameter-to-thickness limits of circular tubes: AISC 360, EN 1993-1-1 and GB 50017 compared",
        version="1.1.1",
        summary=(
            "Puts the diameter-to-thickness limits of a circular hollow section from three codes side by side for "
            "one D/t and yield strength: AISC 360 table B4.1 (0.11·E/F_y for axial compression, 0.07 and "
            "0.31·E/F_y for flexure, F8 only below 0.45·E/F_y), EN 1993-1-1 table 5.2 (50, 70 and 90·ε²) and "
            "GB 50017 table 3.5.1 and clause 7.3.1 (50 to 100·ε_k², and 100·ε_k² for compression members), "
            "with the class or grade each code gives."
        ),
        keywords=(
            "circular hollow section",
            "round HSS",
            "CHS",
            "D/t limit",
            "diameter to thickness",
            "section classification",
            "AISC 360",
            "EN 1993-1-1",
            "GB 50017",
            "code comparison",
            "圆管",
            "圆钢管",
            "径厚比",
            "径厚比限值",
            "截面分类",
            "规范对照",
        ),
        inputs=(
            Param(
                "diameter",
                "Outside diameter of the tube.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Wall thickness used by the code: AISC 360 uses the design wall thickness (0.93 times nominal for "
                "ERW HSS), the other two the nominal thickness. Enter the one for the code you rely on.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength of the steel (F_y, f_y). No default: it depends on the steel.",
                unit="MPa",
                symbol="f_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels in the three codes have yield strengths of about 235 to 690 MPa.",
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity for the AISC limits.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("diameter_to_thickness", "D/t.", "1", "D/t"),
            Output("aisc_compression_class", "AISC axial compression: 1 nonslender, 2 slender.", "1"),
            Output("aisc_flexure_class", "AISC flexure: 1 compact, 2 noncompact, 3 slender.", "1"),
            Output("en_class", "EN 1993-1-1 class 1 to 4.", "1"),
            Output("gb_grade", "GB 50017 grade: 1 to 4 for S1 to S4, 5 above S4.", "1"),
            Output("gb_compression_ratio", "D/t divided by 100·ε_k² (GB compression members).", "1"),
            Output("aisc_compression_limit", "λ_r for axial compression, 0.11·E/F_y.", "1", "λ_r,c"),
            Output("aisc_compact_limit", "λ_p for flexure, 0.07·E/F_y.", "1", "λ_p"),
            Output("aisc_noncompact_limit", "λ_r for flexure, 0.31·E/F_y.", "1", "λ_r"),
            Output("aisc_flexure_maximum", "Upper bound of section F8, 0.45·E/F_y.", "1", "(D/t)_F8"),
            Output("en_class1_limit", "50·ε².", "1", intermediate=True),
            Output("en_class2_limit", "70·ε².", "1", intermediate=True),
            Output("en_class3_limit", "90·ε².", "1", intermediate=True),
            Output("gb_s1_limit", "50·ε_k².", "1", intermediate=True),
            Output("gb_s2_limit", "70·ε_k².", "1", intermediate=True),
            Output("gb_s3_limit", "90·ε_k².", "1", intermediate=True),
            Output("gb_s4_limit", "100·ε_k².", "1", intermediate=True),
            Output("gb_compression_limit", "100·ε_k² for compression members (7.3.1).", "1", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "AISC 360 compression:  λ_r = 0.11·E/F_y",
            "AISC 360 flexure:  λ_p = 0.07·E/F_y,  λ_r = 0.31·E/F_y",
            "AISC 360 F8 applies only for D/t < 0.45·E/F_y",
            "EN 1993-1-1:  ε² = 235/f_y;   class 1, 2, 3:  d/t ≤ 50·ε², 70·ε², 90·ε²",
            "GB 50017:  ε_k² = 235/f_y;   S1 to S4:  D/t ≤ 50, 70, 90, 100·ε_k²",
            "GB 50017 compression members:  D/t ≤ 100·ε_k²",
        ),
        assumptions=(
            "The same yield strength is used in all three codes; the codes define the specified yield strength "
            "differently (for example by thickness range in EN and GB).",
        ),
        limitations=(
            "Classification only: the resistance of slender or class 4 tubes needs the rules each code points to.",
            "The GB grade is that of a member under bending; seismic grades are not covered.",
        ),
        sources=(AISC, EN, GB),
        related=(
            "mechanical/G-1401",
            "mechanical/G-1402",
            "mechanical/G-1403",
            "mechanical/G-1405",
            "mechanical/G-3007",
        ),
        formula=_formula,
    )
)
