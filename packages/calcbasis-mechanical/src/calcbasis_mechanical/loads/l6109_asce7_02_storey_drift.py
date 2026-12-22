"""mechanical/L-6109 — design storey drift, ASCE 7-02 9.5.5.7.1 and 9.5.2.8."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6109"


def _formula(v, ctx):
    warn_edition(ctx)
    factor = v["deflection_factor"] / v["importance_factor"]
    top, bottom = factor * v["upper_deflection"], factor * v["lower_deflection"]
    drift = abs(top - bottom) * v["second_order_factor"]
    limit = v["allowable_ratio"] * v["storey_height"]
    if drift > limit * (1.0 + 1e-9):
        ctx.warn("drift_exceeded", "The design storey drift exceeds the allowable value.")
    return {
        "design_drift": drift,
        "allowable_drift": limit,
        "utilization": drift / limit,
        "drift_ratio": drift / v["storey_height"],
        "upper_design_deflection": top,
        "lower_design_deflection": bottom,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design storey drift under earthquake (ASCE 7-02)",
        version="1.0.0",
        summary="Amplified deflection C_d δ_xe / I, design storey drift and comparison with the allowable storey drift for seismic loads to ASCE 7-02.",
        keywords=(
            "ASCE 7-02",
            "storey drift seismic",
            "deflection amplification factor Cd",
            "allowable story drift",
            "δx = Cd δxe / I",
            "美标地震",
            "地震侧移",
            "位移放大系数",
            "侧移限值",
        ),
        inputs=(
            Param(
                "upper_deflection",
                "Elastic deflection at the top of the storey under the design seismic forces.",
                unit="mm",
                symbol="δ_xe",
                hard_min=0.0,
            ),
            Param(
                "lower_deflection",
                "Elastic deflection at the bottom of the storey.",
                unit="mm",
                symbol="δ_xe,b",
                default=0.0,
                default_reason="Lowest storey.",
                hard_min=0.0,
            ),
            Param(
                "deflection_factor",
                "Deflection amplification factor of the system, from Table 9.5.2.2.",
                symbol="C_d",
                hard_min=1.0,
                hard_max=8.0,
            ),
            Param(
                "importance_factor",
                "Occupancy importance factor (mechanical/L-6008).",
                symbol="I",
                default=1.0,
                default_reason="Seismic Use Group I.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param("storey_height", "Storey height.", unit="mm", symbol="h_sx", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "allowable_ratio",
                "Allowable drift over storey height, from Table 9.5.2.8; between 0.007 and 0.025.",
                symbol="Δ_a/h_sx",
                hard_min=0.005,
                hard_max=0.03,
            ),
            Param(
                "second_order_factor",
                "Factor 1/(1 - θ) for P-delta effects (mechanical/L-6110).",
                symbol="a_d",
                default=1.0,
                default_reason="No P-delta effect.",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("design_drift", "Design storey drift.", "mm", "Δ"),
            Output("allowable_drift", "Allowable storey drift.", "mm", "Δ_a"),
            Output("utilization", "Design over allowable drift.", "1", "Δ/Δ_a"),
            Output("drift_ratio", "Design drift over storey height.", "1", "Δ/h_sx"),
            Output("upper_design_deflection", "Design deflection at the top of the storey.", "mm", "δ_x"),
            Output("lower_design_deflection", "Design deflection at the bottom of the storey.", "mm", "δ_x,b"),
        ),
        formulas=(
            "δ_x = C_d δ_xe/I",
            "Δ = (δ_x − δ_x,b) a_d",
            "Δ ≤ Δ_a = (Δ_a/h_sx) h_sx",
        ),
        assumptions=(
            "The deflections are those of the centre of mass. With torsional irregularity in categories C to F use the edge with the largest difference.",
        ),
        limitations=(
            "The elastic analysis may leave out the upper limit of the period and the minimum 0.044 S_DS I, and the redundancy factor is not used.",
            "The table of allowable drifts is not included.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02("9.5.5.7.1, Eq. 9.5.5.7.1, 9.5.2.8", "Amplification of elastic deflections and the drift check."),
        ),
        related=(
            "mechanical/L-6104",
            "mechanical/L-6110",
        ),
        formula=_formula,
    )
)
