"""mechanical/R-6010 — Column load through a floor of weaker concrete (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    COLUMN_SHAPE,
    column_shape,
)
from ._aci import (
    FY,
    INCH,
    SCOPE_CODES,
    aci318,
    check_range,
)

CALC_ID = "mechanical/R-6010"


def _formula(v, ctx):
    strong, weak = v["column_strength"], v["floor_strength"]
    fy = v["yield_strength"]
    check_range("aci318_95", strong, fy, CALC_ID)
    check_range("aci318_95", weak, None, CALC_ID)
    gross, _ = column_shape(v, CALC_ID)
    steel = v["steel_area"]
    if steel >= 0.08 * gross * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars are above 8 % of the section.",
            hint="Give the area of all long bars in mm².",
        )
    phi = 0.75 * 0.85 if v["ties"] == "spiral" else 0.70 * 0.80
    ratio = strong / weak
    joint = min(strong, weak) if ratio > 1.4 * (1.0 + 1e-9) else strong
    if ratio > 1.4 * (1.0 + 1e-9) and v["held"] == "yes":
        joint = 0.75 * strong + 0.35 * weak

    def strength(f, area):
        return phi * (0.85 * f * (gross - area) + fy * area)

    force = v["axial_force"] * 1000.0
    here = strength(joint, steel)
    result = {
        "utilization": 100.0 * force / here,
        "joint_strength": joint,
        "strength_ratio": ratio,
        "design_strength": here / 1000.0,
        "column_design_strength": strength(strong, steel) / 1000.0,
        "column_use": 100.0 * force / strength(strong, steel),
    }
    if ratio > 1.4 * (1.0 + 1e-9):
        result["spread"] = 24.0 * INCH
    if force > strength(strong, steel) * (1.0 + 1e-9):
        ctx.warn("column_too_weak", "The column itself is too weak for this force.")
    elif force > here * (1.0 + 1e-9):
        extra = (force / phi - 0.85 * joint * (gross - steel) - fy * steel) / (fy - 0.85 * joint)
        result["dowel_area"] = extra
        ctx.warn(
            "joint_too_weak",
            "The floor concrete is too weak at the joint. Add dowels, or place the column concrete in the floor around the column.",
        )
        if steel + extra > 0.08 * gross:
            ctx.warn(
                "too_many_dowels",
                "Bars and dowels together are above 8 % of the section. Place the column concrete in the floor instead.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column load through a floor of weaker concrete (ACI 318-95)",
        version="1.0.0",
        summary="Whether a floor of weaker concrete can pass the load of a column of strong concrete, with the strength that may be used at the joint and the extra dowels, to ACI 318-95, 10.15.",
        keywords=(
            "column load through floor",
            "high strength column",
            "floor concrete strength",
            "slab column joint",
            "dowels",
            "puddling",
            "ACI 318",
            "梁柱混凝土强度不同",
            "节点区承载力",
            "高强混凝土柱",
            "楼盖混凝土",
            "传力",
            "插筋",
        ),
        inputs=(
            *COLUMN_SHAPE,
            positive("column_strength", "Specified cylinder strength of the column concrete.", "MPa", "f_cc"),
            positive("floor_strength", "Specified cylinder strength of the floor concrete.", "MPa", "f_cs"),
            positive("steel_area", "Area of all long bars that run through the floor.", "mm**2", "A_st"),
            FY,
            Param(
                "ties",
                "Ties or a spiral in the column.",
                kind="choice",
                choices=("ties", "spiral"),
                default="ties",
                default_reason="usual",
            ),
            Param(
                "held",
                "Whether beams of about equal height or slabs hold the joint on all four sides.",
                kind="choice",
                choices=("no", "yes"),
            ),
            positive("axial_force", "Factored axial force of the column.", "kN", "P_u"),
        ),
        outputs=(
            Output("utilization", "Axial force over the design strength at the joint.", "percent", "η"),
            Output("joint_strength", "Concrete strength that counts at the joint.", "MPa", "f_j"),
            Output("strength_ratio", "Column strength over floor strength.", "1", "r"),
            Output("design_strength", "Largest design axial force at the joint.", "kN", "φP_j"),
            Output("column_design_strength", "The same for the column between the floors.", "kN", "φP_c"),
            Output("column_use", "Axial force over it.", "percent", "η_c"),
            Output("dowel_area", "Area of extra dowels through the floor. Only when they are needed.", "mm**2", "A_d"),
            Output(
                "spread",
                "How far the column concrete must reach into the slab, if it is placed at the joint. Only for r > 1.4.",
                "mm",
                "b_s",
            ),
        ),
        formulas=(
            "r = f_cc/f_cs, f_j = f_cc for r ≤ 1.4",
            "r > 1.4: f_j = f_cs, or 0.75·f_cc + 0.35·f_cs if held on four sides",
            "φP_j = 0.70·0.80·[0.85·f_j·(A_g − A_st) + f_yk·A_st] with ties, 0.75·0.85 with a spiral",
            "φP_c is the same with f_cc",
            "A_d = [P_u/φ_1 − 0.85·f_j·(A_g − A_st) − f_yk·A_st]/(f_yk − 0.85·f_j), φ_1 = 0.70·0.80 or 0.75·0.85",
            "b_s = 2 ft from the face of the column",
        ),
        assumptions=(
            "The column has an axial force with little bending, so the largest axial force of 10.3.5 decides.",
            "The long bars run straight through the floor and are fully anchored on both sides.",
        ),
        limitations=(
            SCOPE_CODES,
            "With a large moment, check the joint with an axial force and moment calculation (R-4601) for the strength f_j.",
            "The column concrete placed at the joint must be well worked into the floor concrete before both set (10.15.1).",
        ),
        sources=(
            aci318("10.15", "Column loads through floors."),
            aci318("10.3.5", "Largest axial force."),
            aci318("9.3.2.2", "Strength reduction factor."),
        ),
        related=(
            "mechanical/R-4601",
            "mechanical/R-3307",
            "mechanical/R-6001",
        ),
        formula=_formula,
    )
)
