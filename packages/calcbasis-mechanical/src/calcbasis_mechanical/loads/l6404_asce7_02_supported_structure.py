"""mechanical/L-6404 — nonbuilding structures supported by other structures, ASCE 7-02 9.14.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6404"


def _formula(v, ctx):
    warn_edition(ctx)
    ratio = v["supported_weight"] / (v["supported_weight"] + v["supporting_weight"])
    combined = ratio >= 0.25 * (1.0 - 1e-9)
    out = {"weight_ratio": ratio, "combined_analysis": float(combined)}
    if combined:
        rigid = v["period"] < 0.06
        out["combined_response_factor"] = (
            v["support_response_factor"] if rigid else min(v["support_response_factor"], 3.0)
        )
        ctx.warn(
            "combined_analysis",
            "At least 25 % of the weight: analyse the supported and the supporting structure together.",
        )
    else:
        ctx.warn("component_force", "Below 25 % of the weight: use the component force F_p (mechanical/L-6301).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tank or vessel on a supporting structure: which seismic rule applies (ASCE 7-02)",
        version="1.0.0",
        summary="Decides by the 25 % weight limit of ASCE 7-02 whether a vessel, tank or silo on a structure is designed as a component or in one analysis with its support, and gives the R factor.",
        keywords=(
            "ASCE 7-02",
            "nonbuilding structure supported by structure",
            "25 percent weight ratio",
            "vessel on steel structure seismic",
            "combined system R factor",
            "elevated equipment",
            "美标地震",
            "支承在结构上的设备",
            "重量比 25%",
        ),
        inputs=(
            Param(
                "supported_weight",
                "Operating weight of the supported nonbuilding structure.",
                unit="kN",
                symbol="W_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "supporting_weight",
                "Weight of the supporting structure.",
                unit="kN",
                symbol="W_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "period",
                "Fundamental period of the supported structure with its anchorage.",
                unit="s",
                symbol="T_p",
                hard_min=0.0,
            ),
            Param(
                "support_response_factor",
                "Response modification factor of the supporting system, from Table 9.5.2.2.",
                symbol="R_s",
                hard_min=1.0,
                hard_max=8.0,
            ),
        ),
        outputs=(
            Output("weight_ratio", "Share of the supported structure in the total weight.", "1", "W_1/(W_1+W_2)"),
            Output("combined_analysis", "1 = one analysis of both structures, 0 = component force.", "1", "case"),
            Output("combined_response_factor", "Response modification factor of the combined system.", "1", "R"),
        ),
        formulas=(
            "W_1/(W_1 + W_2) < 0.25: component force F_p",
            "otherwise one analysis of both; T_p ≥ 0.06 s: R = min(R_s, 3), T_p < 0.06 s: R = R_s",
        ),
        assumptions=("The nonbuilding structure stands above the base on the other structure.",),
        limitations=(
            "The attachments are designed for the forces from the same analysis.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("9.14.4, 9.14.5.2", "Nonbuilding structures supported by other structures."),),
        related=(
            "mechanical/L-6301",
            "mechanical/L-6402",
        ),
        formula=_formula,
    )
)
