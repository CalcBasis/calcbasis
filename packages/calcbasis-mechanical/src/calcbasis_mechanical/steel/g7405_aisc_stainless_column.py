"""mechanical/G-7405 — stainless steel compression member, AISC 370-21 section E3."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}


CALC_ID = "mechanical/G-7405"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    modulus, fy = MODULUS[v["alloy_family"]], v["yield_strength"]
    if v["elastic_buckling_stress"] is not None:
        elastic = v["elastic_buckling_stress"]
    elif v["slenderness"] is not None:
        elastic = pi**2 * modulus / v["slenderness"] ** 2
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the slenderness is missing. No result is returned.",
            hint="Enter the slenderness L_c/r, or the elastic buckling stress for torsional buckling.",
        )
    ratio = fy / elastic
    if ratio <= (v["beta_0"] / pi) ** 2:
        critical = fy
    elif ratio <= 3.2:
        critical = min(1.2 * v["beta_1"] ** (ratio ** v["alpha"]) * fy, fy)
    else:
        critical = v["beta_2"] * elastic
    slender = pi * sqrt(modulus / elastic)
    if slender > 200.0:
        ctx.warn(
            "very_slender",
            f"The slenderness is {slender:.0f}. Most specifications keep compression members at 200 or less.",
        )
    nominal = critical * (v["effective_area"] if v["effective_area"] is not None else v["gross_area"]) / 1e3
    out = {
        "design_strength": 0.90 * nominal,
        "allowable_strength": nominal / 1.67,
        "nominal_strength": nominal,
        "critical_stress": critical,
        "elastic_stress": elastic,
        "stress_ratio": ratio,
    }
    if v["axial_load"] is not None:
        out["use"] = v["axial_load"] / out["design_strength"]
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored axial force is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel compression member (AISC 370)",
        version="1.0.0",
        summary="Critical stress and available compressive strength of an austenitic or duplex stainless steel column, ANSI/AISC 370-21 section E3.",
        keywords=(
            "AISC 370",
            "stainless steel member",
            "不锈钢结构 美标",
            "stainless steel column",
            "stainless steel compression strength",
            "AISC 370 E3",
            "austenitic column buckling",
            "duplex stainless column",
            "不锈钢柱 受压",
            "不锈钢 屈曲",
            "不锈钢轴心受压",
        ),
        inputs=(
            Param(
                "alloy_family",
                "Family of the stainless steel. It sets the modulus of elasticity: 193,000 MPa for austenitic and 200,000 MPa for duplex steel.",
                kind="choice",
                choices=("austenitic", "duplex"),
            ),
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param("gross_area", "Gross area of the section.", unit="mm**2", symbol="A_g", **_POS),
            Param(
                "slenderness",
                "Effective length over radius of gyration, the larger of the two axes. Leave out when you enter the elastic buckling stress.",
                unit="1",
                symbol="L_c/r",
                required=False,
                **_POS,
            ),
            Param(
                "alpha",
                "Flexural buckling coefficient α from Table E3.1 of AISC 370 for the type of member.",
                unit="1",
                symbol="α",
                hard_max=2.0,
                **_POS,
            ),
            Param(
                "beta_0",
                "Flexural buckling coefficient β_0 from the same row.",
                unit="1",
                symbol="β_0",
                hard_max=3.0,
                **_POS,
            ),
            Param(
                "beta_1",
                "Flexural buckling coefficient β_1 from the same row.",
                unit="1",
                symbol="β_1",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "beta_2",
                "Flexural buckling coefficient β_2 from the same row.",
                unit="1",
                symbol="β_2",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "elastic_buckling_stress",
                "Elastic buckling stress, for example for torsional or flexural-torsional buckling. It takes the place of the slenderness.",
                unit="MPa",
                symbol="F_e",
                required=False,
                **_POS,
            ),
            Param(
                "effective_area",
                "Effective area of a section with slender parts, from G-7720.",
                unit="mm**2",
                symbol="A_e",
                required=False,
                **_POS,
            ),
            Param("axial_load", "Factored axial force (LRFD).", unit="kN", symbol="P_u", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("design_strength", "Design strength, LRFD.", "kN", "φ_c·P_n"),
            Output("allowable_strength", "Allowable strength, ASD.", "kN", "P_n/Ω"),
            Output("use", "Axial force over design strength.", "1", "U"),
            Output("nominal_strength", "Nominal strength.", "kN", "P_n"),
            Output("critical_stress", "Critical stress.", "MPa", "F_cr"),
            Output("elastic_stress", "Elastic buckling stress.", "MPa", "F_e", intermediate=True),
            Output("stress_ratio", "Yield stress over elastic buckling stress.", "1", "F_y/F_e", intermediate=True),
        ),
        formulas=(
            "F_e = π²·E/(L_c/r)²",
            "F_y/F_e ≤ (β_0/π)²: F_cr = F_y",
            "F_y/F_e ≤ 3.20: F_cr = 1.2·β_1^((F_y/F_e)^α)·F_y",
            "F_y/F_e > 3.20: F_cr = β_2·F_e",
            "P_n = F_cr·A_g, or F_cr·A_e with slender parts",
            "φ·P_n = 0.90·P_n, P_n/Ω = P_n/1.67",
        ),
        assumptions=(
            "The available strength uses a resistance factor of 0.90 (LRFD) or a safety factor of 1.67 (ASD).",
            "The four coefficients are inputs. Table E3.1 has one row for rectangular tubes, one for major-axis buckling of I-shapes, welded boxes and round tubes, and one for all other cases.",
        ),
        limitations=(
            "Single angles have more rules in section E5 of the specification.",
            "The member must keep to the materials that AISC 370 covers.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-21, Specification for Structural Stainless Steel Buildings, June 11, 2021",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/globalassets/aisc/publications/standards/a370-21w.pdf",
                license_status="method_cited",
                section="Section E3, equations E3-1 to E3-5; section E1",
                note="Critical stress, elastic buckling stress and resistance factor. Method cited; text not reproduced. Read on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-7720",
            "mechanical/G-7721",
            "mechanical/G-7403",
        ),
        formula=_formula,
    )
)
