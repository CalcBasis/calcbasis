"""mechanical/L-6110 — stability coefficient for P-delta effects, ASCE 7-02 9.5.5.7.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6110"


def _formula(v, ctx):
    warn_edition(ctx)
    cd = v["deflection_factor"]
    theta = v["vertical_load"] * v["design_drift"] / (v["storey_shear"] * v["storey_height"] * cd)
    limit = min(0.5 / (v["demand_ratio"] * cd), 0.25)
    out = {"stability_coefficient": theta, "stability_limit": limit, "utilization": theta / limit}
    if theta > limit * (1.0 + 1e-9):
        ctx.warn(
            "unstable",
            "The stability coefficient exceeds its limit: the structure is potentially unstable and must be redesigned.",
        )
    elif theta > 0.10 * (1.0 + 1e-9):
        ctx.warn("second_order", "The stability coefficient exceeds 0.10: include P-delta effects in forces and drift.")
        out["drift_factor"] = 1.0 / (1.0 - theta)
        out["amplified_drift"] = v["design_drift"] / (1.0 - theta)
    else:
        out["drift_factor"] = 1.0
        out["amplified_drift"] = v["design_drift"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stability coefficient for seismic P-delta effects (ASCE 7-02)",
        version="1.0.0",
        summary="Stability coefficient θ of a storey under seismic load to ASCE 7-02, its limit θ_max, and the amplified storey drift when P-delta effects must be included.",
        keywords=(
            "ASCE 7-02",
            "P-delta seismic",
            "stability coefficient theta",
            "theta max",
            "second order storey drift",
            "美标地震",
            "稳定系数",
            "地震重力附加弯矩",
            "位移放大",
        ),
        inputs=(
            Param(
                "vertical_load",
                "Total vertical design load at and above the level; load factors need not exceed 1.0.",
                unit="kN",
                symbol="P_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_drift",
                "Design storey drift, with C_d (mechanical/L-6109).",
                unit="mm",
                symbol="Δ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "storey_shear",
                "Seismic shear of the storey.",
                unit="kN",
                symbol="V_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("storey_height", "Storey height.", unit="mm", symbol="h_sx", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "deflection_factor",
                "Deflection amplification factor of the system, from Table 9.5.2.2.",
                symbol="C_d",
                hard_min=1.0,
                hard_max=8.0,
            ),
            Param(
                "demand_ratio",
                "Shear demand over shear capacity of the storey.",
                symbol="β",
                default=1.0,
                default_reason="Permitted conservative value.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("stability_coefficient", "Stability coefficient.", "1", "θ"),
            Output("stability_limit", "Largest permitted stability coefficient.", "1", "θ_max"),
            Output("utilization", "Stability coefficient over its limit.", "1", "θ/θ_max"),
            Output("drift_factor", "Factor on the storey drift.", "1", "a_d"),
            Output("amplified_drift", "Storey drift with P-delta effects.", "mm", "Δ_2"),
        ),
        formulas=(
            "θ = P_x Δ/(V_x h_sx C_d)",
            "θ_max = 0.5/(β C_d) ≤ 0.25",
            "θ ≤ 0.10: no P-delta effects; 0.10 < θ ≤ θ_max: Δ_2 = Δ/(1 − θ)",
        ),
        assumptions=("Δ and V_x occur at the same time.",),
        limitations=(
            "The increase of forces and moments needs a rational analysis; the standard gives the factor for drift only.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("9.5.5.7.2, Eq. 9.5.5.7.2-1 and -2", "Stability coefficient, limit and factor on drift."),),
        related=(
            "mechanical/L-6109",
            "mechanical/L-6106",
        ),
        formula=_formula,
    )
)
