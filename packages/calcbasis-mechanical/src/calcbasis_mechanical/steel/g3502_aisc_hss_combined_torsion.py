"""mechanical/G-3502 — HSS under combined torsion, shear, flexure and axial force, AISC 360 section H3.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3502"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_H32 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter H, section H3.2 (HSS "
    "subjected to combined torsion, shear, flexure and axial force)",
    publisher="AISC",
    license_status="method_cited",
    note="When T_r ≤ 0.20·T_c the torsion may be neglected and section H1 used. Otherwise (P_r/P_c + "
    "M_rx/M_cx + M_ry/M_cy) + (V_r/V_c + T_r/T_c)² ≤ 1.0 (H3-6), with V_r/V_c the larger of the values "
    "for the two axes and all terms positive. Method cited; text not reproduced. Checked against the "
    "text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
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
    if v["required_moment_minor"] > 0.0:
        if v["available_moment_minor"] is None:
            raise CalcError(
                "missing_input",
                "available_moment_minor is needed when required_moment_minor is not zero.",
                hint="Give the available minor-axis flexural strength on the same basis as the other strengths.",
            )
        moment += v["required_moment_minor"] / v["available_moment_minor"]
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
        version="1.1.0",
        summary=(
            "Interaction check for a round or rectangular HSS that carries torsion together with shear, "
            "bending about one or both axes and axial force, by AISC 360 section H3.2. The normal-stress "
            "ratios add directly and the shear-stress ratios add and are squared. Give required and "
            "available strengths on the same basis, LRFD or ASD."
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
            Param(
                "required_shear",
                "Required shear strength; with shear along both axes, that of the axis with the larger V_r/V_c.",
                unit="kN",
                symbol="V_r",
                hard_min=0.0,
            ),
            Param("available_shear", "Available shear strength (G-3404).", unit="kN", symbol="V_c", **_POS),
            Param(
                "required_moment",
                "Required flexural strength, about the major axis when there are two moments.",
                unit="kN*m",
                symbol="M_r",
                hard_min=0.0,
            ),
            Param(
                "available_moment",
                "Available flexural strength (G-3006 or G-3007).",
                unit="kN*m",
                symbol="M_c",
                **_POS,
            ),
            Param(
                "required_moment_minor",
                "Required flexural strength about the minor axis.",
                unit="kN*m",
                symbol="M_ry",
                default=0.0,
                default_reason="bending about one axis unless you give it",
                hard_min=0.0,
            ),
            Param(
                "available_moment_minor",
                "Available flexural strength about the minor axis. Needed with a minor-axis moment.",
                unit="kN*m",
                symbol="M_cy",
                required=False,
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
            Output("moment_ratio", "M_rx/M_cx + M_ry/M_cy.", "1", intermediate=True),
            Output("shear_ratio", "V_r/V_c.", "1", intermediate=True),
            Output("torsion_ratio", "T_r/T_c.", "1", intermediate=True),
        ),
        formulas=("(P_r/P_c + M_rx/M_cx + M_ry/M_cy) + (V_r/V_c + T_r/T_c)² ≤ 1.0",),
        assumptions=(
            "All strengths are on the same basis, and the forces occur at the same cross-section.",
            "The required strengths are entered as magnitudes. With shear along both axes, give the shear "
            "whose ratio V_r/V_c is larger.",
        ),
        limitations=(
            "The check is made at one cross-section; repeat it where the forces peak.",
            "Open sections in torsion are covered by section H3.3, not here.",
        ),
        sources=(AISC_H32,),
        related=("mechanical/G-3501", "mechanical/G-3404", "mechanical/G-4001"),
        formula=_formula,
    )
)
