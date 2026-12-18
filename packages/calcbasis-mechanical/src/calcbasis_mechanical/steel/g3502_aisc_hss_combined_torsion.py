"""mechanical/G-3502 — HSS under combined torsion, shear, flexure and axial force, AISC 360 section H3.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3502"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_H32 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter H, section H3.2 (HSS subjected to "
    "combined torsion, shear, flexure and axial force)",
    publisher="AISC",
    license_status="method_cited",
    note="When T_r ≤ 0.20·T_c the torsion may be neglected and section H1 used. Otherwise (P_r/P_c + M_r/M_c) + "
    "(V_r/V_c + T_r/T_c)² ≤ 1.0. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def _formula(v, ctx):
    axial = 0.0
    if v["required_axial"] > 0.0:
        if v["available_axial"] is None:
            raise CalcError(
                "missing_input",
                "available_axial is needed when required_axial is not zero.",
                hint="Give the available axial strength on the same basis as the other strengths.",
            )
        axial = v["required_axial"] / v["available_axial"]
    moment = v["required_moment"] / v["available_moment"]
    shear = v["required_shear"] / v["available_shear"]
    torsion = v["required_torsion"] / v["available_torsion"]
    utilization = (axial + moment) + (shear + torsion) ** 2
    if torsion <= 0.20:
        ctx.warn(
            "torsion_may_be_neglected",
            f"T_r/T_c = {torsion:.2f} is not above 0.20: AISC 360 lets the torsion be neglected and the member "
            "checked by section H1 (G-4001). The value reported here still includes it.",
        )
    if utilization > 1.0 + 1e-9:
        ctx.warn("strength_exceeded", f"The interaction value is {utilization:.2f}, above 1.0.")
    return {
        "utilization": utilization,
        "axial_ratio": axial,
        "moment_ratio": moment,
        "shear_ratio": shear,
        "torsion_ratio": torsion,
    }


register(
    Calculation(
        id=CALC_ID,
        name="HSS under combined torsion, shear, flexure and axial force (AISC 360 H3.2)",
        version="1.0.0",
        summary=(
            "Interaction check for a round or rectangular HSS that carries torsion together with shear, bending "
            "and axial force, by AISC 360 section H3.2. The normal-stress ratios add directly and the "
            "shear-stress ratios add and are squared. Give required and available strengths on the same basis, "
            "LRFD or ASD."
        ),
        keywords=(
            "AISC 360",
            "H3.2",
            "HSS combined torsion",
            "torsion and shear",
            "interaction equation",
            "torsion flexure axial",
            "H3-6",
            "美标",
            "空心型钢",
            "扭剪弯轴共同作用",
            "相关公式",
            "受扭",
        ),
        inputs=(
            Param("required_torsion", "Required torsional strength.", unit="kN*m", symbol="T_r", hard_min=0.0),
            Param("available_torsion", "Available torsional strength (G-3501).", unit="kN*m", symbol="T_c", **_POS),
            Param("required_shear", "Required shear strength.", unit="kN", symbol="V_r", hard_min=0.0),
            Param("available_shear", "Available shear strength (G-3404).", unit="kN", symbol="V_c", **_POS),
            Param("required_moment", "Required flexural strength.", unit="kN*m", symbol="M_r", hard_min=0.0),
            Param(
                "available_moment",
                "Available flexural strength (G-3006 or G-3007).",
                unit="kN*m",
                symbol="M_c",
                **_POS,
            ),
            Param(
                "required_axial",
                "Required axial strength (magnitude).",
                unit="kN",
                symbol="P_r",
                default=0.0,
                default_reason="no axial force unless you give it",
                hard_min=0.0,
            ),
            Param(
                "available_axial",
                "Available axial strength, in tension or compression as applies. Needed with an axial force.",
                unit="kN",
                symbol="P_c",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("utilization", "Value of the interaction; must not exceed 1.0.", "1"),
            Output("axial_ratio", "P_r/P_c.", "1", intermediate=True),
            Output("moment_ratio", "M_r/M_c.", "1", intermediate=True),
            Output("shear_ratio", "V_r/V_c.", "1", intermediate=True),
            Output("torsion_ratio", "T_r/T_c.", "1", intermediate=True),
        ),
        formulas=("(P_r/P_c + M_r/M_c) + (V_r/V_c + T_r/T_c)² ≤ 1.0",),
        assumptions=(
            "All strengths are on the same basis, and the forces occur at the same cross-section.",
            "Bending is about one axis.",
        ),
        limitations=(
            "Biaxial bending with torsion is not covered by this equation.",
            "Open sections in torsion are covered by section H3.3, not here.",
        ),
        sources=(AISC_H32,),
        related=("mechanical/G-3501", "mechanical/G-3404", "mechanical/G-4001"),
        formula=_formula,
    )
)
