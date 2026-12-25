"""mechanical/G-7734 — round stainless steel tube in bending, AISC 370-25 section F8."""

from __future__ import annotations

from math import pi

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


CALC_ID = "mechanical/G-7734"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    modulus, fy, outer, wall = MODULUS[v["alloy_family"]], v["yield_strength"], v["diameter"], v["wall_thickness"]
    inner = outer - 2.0 * wall
    if inner <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall fills the tube. No result is returned.",
            hint="Check the diameter and the wall thickness.",
        )
    elastic = pi * (outer**4 - inner**4) / (32.0 * outer)
    plastic = (outer**3 - inner**3) / 6.0
    slender, compact, limit = outer / wall, 0.08 * modulus / fy, 0.31 * modulus / fy
    if slender > limit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall is slender, D/t = {slender:.0f} is above {limit:.0f}. No result is returned.",
            hint="Use a thicker wall. Section F8 only covers compact and noncompact tubes.",
        )
    full = fy * plastic
    buckling = full if slender <= compact else (0.068 * limit / slender + 1.0) * fy * elastic
    nominal = min(full, buckling) / 1e6
    out = {
        "nominal_strength": nominal,
        "plastic_moment": full / 1e6,
        "buckling_strength": buckling / 1e6,
        "slenderness": slender,
        "compact_limit": compact,
        "slender_limit": limit,
        "section_modulus": elastic / 1e3,
        "plastic_modulus": plastic / 1e3,
    }

    out["design_strength"], out["allowable_strength"] = 0.90 * nominal, nominal / 1.67
    if v["moment"] is not None:
        out["use"] = v["moment"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored moment is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel round tube in bending (AISC 370-25)",
        version="1.0.0",
        summary="Flexural strength of a round stainless steel tube or pipe with local buckling of the wall, ANSI/AISC 370-25 section F8.",
        keywords=(
            "AISC 370",
            "stainless steel member",
            "不锈钢结构 美标",
            "stainless round HSS bending",
            "stainless pipe bending strength",
            "stainless tube flexural strength",
            "AISC 370 F8",
            "stainless D/t limit",
            "stainless handrail tube",
            "不锈钢圆管 受弯",
            "不锈钢圆管 径厚比",
            "不锈钢钢管 抗弯",
        ),
        inputs=(
            Param(
                "alloy_family",
                "Family of the stainless steel. It sets the modulus of elasticity: 193,000 MPa for austenitic and 200,000 MPa for duplex steel.",
                kind="choice",
                choices=("austenitic", "duplex"),
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress. For a cold-formed tube the average yield stress of section B4.3 is also permitted.",
                unit="MPa",
                symbol="F_y",
                **_POS,
            ),
            Param("diameter", "Outside diameter.", unit="mm", symbol="D", **_POS),
            Param(
                "wall_thickness",
                "Design wall thickness. Use the design thickness: 0.95 times the nominal one for hollow sections and for parts up to 5 mm, unless the product standard keeps the tolerance within 5 %.",
                unit="mm",
                symbol="t",
                **_POS,
            ),
            Param("moment", "Factored moment (LRFD).", unit="kN*m", symbol="M_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("design_strength", "Design flexural strength, LRFD.", "kN*m", "φ·M_n"),
            Output("allowable_strength", "Allowable flexural strength, ASD.", "kN*m", "M_n/Ω"),
            Output("use", "Moment over design strength.", "1", "U"),
            Output("nominal_strength", "Nominal strength.", "kN*m", "M_n"),
            Output("plastic_moment", "Plastic moment.", "kN*m", "M_p"),
            Output(
                "buckling_strength",
                "Nominal strength for local buckling. Equal to M_p for a compact tube.",
                "kN*m",
                "M_b",
            ),
            Output("slenderness", "Diameter over wall thickness.", "1", "λ"),
            Output("compact_limit", "Limit of a compact tube.", "1", "λ_p"),
            Output("slender_limit", "Limit of a noncompact tube.", "1", "λ_r"),
            Output("section_modulus", "Elastic section modulus.", "cm^3", "S", intermediate=True),
            Output("plastic_modulus", "Plastic section modulus.", "cm^3", "Z", intermediate=True),
        ),
        formulas=(
            "D_i = D − 2·t",
            "S = π·(D⁴ − D_i⁴)/(32·D), Z = (D³ − D_i³)/6",
            "λ = D/t, λ_p = 0.08·E/F_y, λ_r = 0.31·E/F_y",
            "λ ≤ λ_p: M_n = M_p = F_y·Z",
            "λ_p < λ ≤ λ_r: M_n = (0.068·λ_r/λ + 1)·F_y·S ≤ M_p",
            "φ = 0.90, Ω = 1.67",
        ),
        assumptions=("The tube is round and has the same wall thickness all around.",),
        limitations=(
            "Tubes with a slender wall are refused.",
            "Shear, torsion, local loads and deflection need their own checks. Shear and torsion are in mechanical/G-7738.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section F8, equations F8-1 and F8-2; Table B4.1b, case 8",
                note="Yielding and local buckling of the wall. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Section moduli of a round tube.",
            ),
        ),
        related=(
            "mechanical/G-7738",
            "mechanical/G-7733",
            "mechanical/G-7737",
            "mechanical/G-7404",
        ),
        formula=_formula,
    )
)
