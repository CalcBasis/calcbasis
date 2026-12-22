"""mechanical/L-6311 — seismic relative displacement of components, ASCE 7-02 9.6.1.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6311"


def _formula(v, ctx):
    warn_edition(ctx)
    ra, hx, hy = v["allowable_ratio"], v["upper_height"], v["lower_height"]
    if v["arrangement"] == "same_structure":
        if hy > hx:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the lower point lies above the upper point.",
                hint="Give the larger height as upper_height.",
            )
        calculated = abs(v["upper_deflection"] - v["lower_deflection"])
        limit = (hx - hy) * ra
    else:
        calculated = v["upper_deflection"] + v["lower_deflection"]
        limit = hx * ra + hy * (v["allowable_ratio_b"] if v["allowable_ratio_b"] is not None else ra)
    if calculated > limit * (1.0 + 1e-9):
        ctx.warn("limit_governs", "The displacement need not be taken above the value from the allowable drift.")
    return {
        "relative_displacement": min(calculated, limit),
        "calculated_displacement": calculated,
        "upper_limit": limit,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic relative displacement of components (ASCE 7-02)",
        version="1.0.0",
        summary="Relative displacement D_p that pipes, cladding and other components must follow between two points of one structure or of two structures under earthquake, to ASCE 7-02.",
        keywords=(
            "ASCE 7-02",
            "seismic relative displacement",
            "Dp",
            "differential displacement",
            "pipe between buildings",
            "cladding drift",
            "anchor point displacement",
            "美标地震",
            "相对位移",
            "管道锚固点位移差",
        ),
        inputs=(
            Param(
                "arrangement",
                "Both points on the same structure, or on separate structures.",
                kind="choice",
                choices=("same_structure", "separate_structures"),
            ),
            Param("upper_height", "Height of the upper point above the base.", unit="mm", symbol="h_x", hard_min=0.0),
            Param("lower_height", "Height of the lower point above the base.", unit="mm", symbol="h_y", hard_min=0.0),
            Param(
                "upper_deflection",
                "Design deflection at the upper point, C_d δ_e/I (mechanical/L-6109).",
                unit="mm",
                symbol="δ_x",
                hard_min=0.0,
            ),
            Param(
                "lower_deflection",
                "Design deflection at the lower point, on the same or the other structure.",
                unit="mm",
                symbol="δ_y",
                hard_min=0.0,
            ),
            Param(
                "allowable_ratio",
                "Allowable drift ratio of the structure with the upper point, from Table 9.5.2.8.",
                symbol="Δ_aA/h_sx",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.1,
            ),
            Param(
                "allowable_ratio_b",
                "Allowable drift ratio of the other structure; same as the first when left out.",
                symbol="Δ_aB/h_sx",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.1,
            ),
        ),
        outputs=(
            Output("relative_displacement", "Relative displacement to design for.", "mm", "D_p"),
            Output("calculated_displacement", "Displacement from the deflections.", "mm", "D_p0"),
            Output("upper_limit", "Displacement from the allowable drift.", "mm", "D_p,max"),
        ),
        formulas=(
            "same structure: D_p = δ_x − δ_y ≤ (h_x − h_y) Δ_aA/h_sx",
            "separate structures: D_p = |δ_x| + |δ_y| ≤ h_x Δ_aA/h_sx + h_y Δ_aB/h_sx",
        ),
        assumptions=("The deflections are those of the design earthquake, with the deflection amplification factor.",),
        limitations=(
            "Displacements from other loads come on top.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("9.6.1.4, Eq. 9.6.1.4-1 to 9.6.1.4-4", "Relative displacements and their upper limits."),),
        related=(
            "mechanical/L-6109",
            "mechanical/L-6212",
        ),
        formula=_formula,
    )
)
