"""mechanical/L-6212 — seismic separation of structures, ASCE 7-02 9.5.2.8."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6212"


def _formula(v, ctx):
    warn_edition(ctx)
    a = v["deflection_factor_a"] * v["deflection_a"] / v["importance_factor_a"]
    b = v["deflection_factor_b"] * v["deflection_b"] / v["importance_factor_b"]
    out = {"required_gap": a + b, "design_deflection_a": a, "design_deflection_b": b}
    if v["provided_gap"] is not None:
        out["utilization"] = (a + b) / v["provided_gap"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("pounding", "The gap is smaller than the sum of the design deflections: the structures can pound.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic gap between adjacent structures (ASCE 7-02)",
        version="1.0.0",
        summary="Width of a seismic joint between two structures, or parts of one, to ASCE 7-02: the sum of the total design deflections δ = C_d δ_e/I at the same height.",
        keywords=(
            "ASCE 7-02",
            "seismic separation",
            "building separation",
            "seismic joint width",
            "pounding",
            "expansion joint seismic",
            "美标地震",
            "防震缝宽度",
            "建筑间距",
        ),
        inputs=(
            Param(
                "deflection_a",
                "Deflection of structure A under the seismic design forces, elastic analysis.",
                unit="mm",
                symbol="δ_ea",
                hard_min=0.0,
            ),
            Param(
                "deflection_b", "The same of structure B at the same height.", unit="mm", symbol="δ_eb", hard_min=0.0
            ),
            Param(
                "deflection_factor_a",
                "Deflection amplification factor of A, from Table 9.5.2.2.",
                symbol="C_da",
                hard_min=1.0,
                hard_max=6.5,
            ),
            Param(
                "deflection_factor_b",
                "Deflection amplification factor of B.",
                symbol="C_db",
                hard_min=1.0,
                hard_max=6.5,
            ),
            Param(
                "importance_factor_a",
                "Occupancy importance factor of A.",
                symbol="I_a",
                default=1.0,
                default_reason="Seismic Use Group I.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "importance_factor_b",
                "Occupancy importance factor of B.",
                symbol="I_b",
                default=1.0,
                default_reason="Seismic Use Group I.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "provided_gap",
                "Gap that is provided.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("required_gap", "Gap that avoids contact.", "mm", "s_min"),
            Output("design_deflection_a", "Total design deflection of A.", "mm", "δ_a"),
            Output("design_deflection_b", "Total design deflection of B.", "mm", "δ_b"),
            Output("utilization", "Required over provided gap.", "1", "s_min/s"),
        ),
        formulas=(
            "δ_a = C_da δ_ea/I_a, δ_b = C_db δ_eb/I_b",
            "s_min = δ_a + δ_b",
        ),
        assumptions=(
            "The two structures may move towards each other at the same time.",
            "Torsion and P-delta effects are part of the deflections that are given.",
        ),
        limitations=(
            "The 2002 edition asks for a distance that avoids damaging contact and gives no equation; the sum of both deflections is the safe reading. Newer editions may allow another combination.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("9.5.2.8, 9.5.5.7.1", "Separation of structures and the design deflection."),),
        related=(
            "mechanical/L-6109",
            "mechanical/L-6311",
        ),
        formula=_formula,
    )
)
