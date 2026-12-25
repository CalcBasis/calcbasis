"""mechanical/G-7781 — cast iron and wrought iron columns, AISC 342-22 chapter I."""

from __future__ import annotations

from math import pi

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7781"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    slender, trust = v["effective_length"] * 1e3 / v["radius_of_gyration"], v["knowledge_factor"]
    cast = v["material"] == "cast_iron"
    modulus = 138000.0 if cast else 170000.0
    elastic = pi**2 * modulus / slender**2
    if cast:
        critical = 117.0 if slender <= 108.0 else elastic
    else:
        fy = v["yield_strength"]
        if fy is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: wrought iron needs its lower-bound yield stress. No result is returned.",
                hint="Enter a test value, or the default value from G-7767.",
            )
        ratio = fy / elastic
        critical = 0.658**ratio * fy if ratio <= 2.25 else 0.877 * elastic
    area = v["area"] * 1e2
    out = {
        "compression_strength": critical * area / 1e3,
        "slenderness": slender,
        "critical_stress": critical,
        "elastic_stress": elastic,
    }
    if v["compression"] is not None:
        out["use"] = v["compression"] / (trust * out["compression_strength"])
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The compression is above the strength of the column.")
        if v["moment"]:
            if v["section_modulus"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: section_modulus is missing. No result is returned.",
                    hint="Enter the elastic section modulus, or leave out the moment.",
                )
            mean, bending = v["compression"] * 1e3 / area, v["moment"] * 1e6 / (v["section_modulus"] * 1e3)
            out |= {
                "least_stress": mean - bending,
                "largest_stress": mean + bending,
                "moment_limit": mean * v["section_modulus"] * 1e3 / 1e6,
            }
            if cast and mean < bending:
                ctx.warn(
                    "tension_not_allowed",
                    "One edge of the cast iron is in tension. The standard does not allow any tension in cast iron.",
                )
    elif v["moment"]:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a moment needs the compression at the same time. No result is returned.",
            hint="Enter compression.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cast iron or wrought iron column in an old building (AISC 342-22)",
        version="1.0.0",
        summary="Lower-bound compressive strength of a historic cast iron or wrought iron column, its use under compression, and a check that no part of a cast iron section goes into tension.",
        keywords=(
            "AISC 342",
            "existing building seismic evaluation",
            "既有结构 抗震评估 AISC 342",
            "cast iron column strength",
            "wrought iron column strength",
            "historic cast iron column capacity",
            "old iron column buckling",
            "17 ksi cast iron",
            "铸铁柱 承载力",
            "锻铁柱 承载力",
            "历史建筑 铸铁柱",
            "铸铁 受拉 不允许",
        ),
        inputs=(
            Param(
                "material",
                "cast_iron: historic grey cast iron. wrought_iron: historic wrought iron.",
                kind="choice",
                choices=("cast_iron", "wrought_iron"),
            ),
            Param("area", "Gross area of the section.", unit="cm^2", symbol="A_g", **_POS),
            Param("radius_of_gyration", "Least radius of gyration.", unit="mm", symbol="r", **_POS),
            Param("effective_length", "Effective length of the column.", unit="m", symbol="L_c", **_POS),
            Param(
                "yield_strength",
                "Lower-bound yield stress of the wrought iron.",
                unit="MPa",
                symbol="F_yL",
                required=False,
                **_POS,
            ),
            Param(
                "compression",
                "Compression as a force-controlled action, at the time of the moment. Use the least value for the tension check.",
                unit="kN",
                symbol="P_UF",
                required=False,
                **_POS,
            ),
            Param(
                "moment",
                "Moment at the same time.",
                unit="kN*m",
                symbol="M_UF",
                hard_min=0.0,
                default=0.0,
                default_reason="No bending.",
            ),
            Param(
                "section_modulus",
                "Elastic section modulus for this moment.",
                unit="cm^3",
                symbol="S",
                required=False,
                **_POS,
            ),
            Param(
                "knowledge_factor",
                "Knowledge factor. AISC 342 sets 0.75 for cast and wrought iron.",
                unit="1",
                symbol="κ",
                default=0.75,
                default_reason="Value for cast and wrought iron.",
                hard_max=0.75,
                **_POS,
            ),
        ),
        outputs=(
            Output("compression_strength", "Lower-bound compressive strength.", "kN", "P_CL"),
            Output("use", "Compression over strength.", "1", "U"),
            Output("moment_limit", "Largest moment without tension in the section.", "kN*m", "M_0"),
            Output("least_stress", "Least compressive stress. Negative is tension.", "MPa", "σ_min"),
            Output("largest_stress", "Largest compressive stress.", "MPa", "σ_max"),
            Output("slenderness", "Slenderness.", "1", "λ", intermediate=True),
            Output("critical_stress", "Critical stress.", "MPa", "F_cr", intermediate=True),
            Output("elastic_stress", "Elastic buckling stress.", "MPa", "F_e", intermediate=True),
        ),
        formulas=(
            "λ = L_c/r, F_e = π²·E/λ²",
            "cast iron, E = 138000 MPa: F_cr = 117 MPa for λ ≤ 108, F_e above",
            "wrought iron, E = 170000 MPa, F_yL/F_e ≤ 2.25: F_cr = 0.658^(F_yL/F_e)·F_yL",
            "wrought iron, F_yL/F_e > 2.25: F_cr = 0.877·F_e",
            "P_CL = F_cr·A_g, U = P_UF/(κ·P_CL)",
            "σ_min = P_UF/A_g − M_UF/S, σ_max = P_UF/A_g + M_UF/S",
            "cast iron: σ_min ≥ 0, M_0 = P_UF·S/A_g",
        ),
        assumptions=(
            "The section has no slender walls and no large casting faults.",
            "Bending adds to compression at the edge, elastic stresses.",
        ),
        limitations=(
            "AISC 342 works together with ASCE/SEI 41, which sets the seismic hazard, the analysis and the demands. These are inputs.",
            "Cast iron beams must not carry seismic forces.",
            "Walls of old cast columns are often uneven, because the core moved in the mould. Measure the wall before you rely on the area.",
            "For wrought iron with bending, check the member with the interaction rules of AISC 360.",
            "The column must also follow the sway of the building.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 342-22, Seismic Provisions for Evaluation and Retrofit of Existing Structural Steel Buildings, August 1, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Chapter I, equations I3-1 to I3-4, sections I2 and I3.2; section B2 for κ",
                note="Moduli, critical stress of cast iron, wrought iron with the rules of AISC 360, no tension in cast iron. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section E3, equations E3-2 to E3-4",
                note="Critical stress of wrought iron. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7767",
            "mechanical/G-7776",
            "mechanical/G-7779",
        ),
        formula=_formula,
    )
)
