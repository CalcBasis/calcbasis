"""mechanical/G-4104 — conservative linear summation of utilizations, EN 1993-1-1 clause 6.2.1(7)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4104"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.1(7)",
    note="As a conservative approximation for all cross-section classes: N_Ed/N_Rd + M_y,Ed/M_y,Rd + "
    "M_z,Ed/M_z,Rd ≤ 1, with the design resistances for the class of the section. Method cited; text not "
    "reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def _formula(v, ctx):
    axial = v["design_axial"] / v["axial_resistance"]
    major = v["design_moment_y"] / v["moment_resistance_y"]
    minor = 0.0
    if v["design_moment_z"] > 0.0:
        if v["moment_resistance_z"] is None:
            raise CalcError(
                "missing_input",
                "moment_resistance_z is needed when design_moment_z is not zero.",
                hint="Give the design bending resistance about the minor axis.",
            )
        minor = v["design_moment_z"] / v["moment_resistance_z"]
    total = axial + major + minor
    if total > 1.0 + 1e-9:
        ctx.warn("resistance_exceeded", f"The summed utilization is {total:.2f}, above 1.0.")
    return {"utilization": total, "axial_ratio": axial, "moment_ratio_y": major, "moment_ratio_z": minor}


register(
    Calculation(
        id=CALC_ID,
        name="Linear interaction of axial force and bending (EN 1993-1-1 6.2.1(7))",
        version="1.0.0",
        summary=(
            "The conservative cross-section check of Eurocode 3 that simply adds the utilizations for axial "
            "force and for bending about each axis. It applies to every class of section and needs only the "
            "three resistances. A section that fails it may still pass the more exact rules of clause 6.2.9."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "6.2.1(7)",
            "linear interaction",
            "axial force and bending",
            "conservative check",
            "utilization",
            "cross-section resistance",
            "欧标",
            "线性相关式",
            "压弯截面",
            "弯矩与轴力",
        ),
        inputs=(
            Param("design_axial", "Design axial force (magnitude).", unit="kN", symbol="N_Ed", hard_min=0.0),
            Param(
                "design_moment_y",
                "Design bending moment about the major axis.",
                unit="kN*m",
                symbol="M_y,Ed",
                hard_min=0.0,
            ),
            Param(
                "axial_resistance",
                "Design axial resistance of the cross-section, for tension or compression as applies.",
                unit="kN",
                symbol="N_Rd",
                **_POS,
            ),
            Param(
                "moment_resistance_y",
                "Design bending resistance about the major axis, for the class of the section.",
                unit="kN*m",
                symbol="M_y,Rd",
                **_POS,
            ),
            Param(
                "design_moment_z",
                "Design bending moment about the minor axis.",
                unit="kN*m",
                symbol="M_z,Ed",
                default=0.0,
                default_reason="no minor-axis bending unless you give it",
                hard_min=0.0,
            ),
            Param(
                "moment_resistance_z",
                "Design bending resistance about the minor axis. Needed with a minor-axis moment.",
                unit="kN*m",
                symbol="M_z,Rd",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("utilization", "Sum of the three ratios; must not exceed 1.0.", "1"),
            Output("axial_ratio", "N_Ed/N_Rd.", "1", intermediate=True),
            Output("moment_ratio_y", "M_y,Ed/M_y,Rd.", "1", intermediate=True),
            Output("moment_ratio_z", "M_z,Ed/M_z,Rd.", "1", intermediate=True),
        ),
        formulas=("N_Ed/N_Rd + M_y,Ed/M_y,Rd + M_z,Ed/M_z,Rd ≤ 1",),
        assumptions=(
            "The resistances already include any reduction for shear and, for class 4 sections, the effective section.",
        ),
        limitations=(
            "This is a cross-section check; member buckling is checked by clause 6.3 (G-4105).",
            "Class 4 sections also need the moments from the shift of the effective centroid, which you must "
            "add to the design moments.",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4101", "mechanical/G-4102", "mechanical/G-4105"),
        formula=_formula,
    )
)
