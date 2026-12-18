"""mechanical/G-4301 — multiplier B1 for P-δ effects, AISC 360 appendix 8."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4301"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_APP8 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, appendix 8 (Approximate analysis), "
    "section 8.2.1 (Multiplier B1 for P-δ effects)",
    publisher="AISC",
    license_status="method_cited",
    note="B1 = C_m/(1 − α·P_r/P_e1) ≥ 1, with α = 1.0 (LRFD) or 1.6 (ASD). Without transverse loading between "
    "supports C_m = 0.6 − 0.4·(M_1/M_2), M_1/M_2 positive in reverse curvature; with transverse loading C_m may "
    "be taken as 1.0. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def moment_factor(transverse_load, ratio):
    """C_m of appendix 8."""
    if transverse_load == "present":
        return 1.0
    if transverse_load != "none":
        raise CalcError(
            "invalid_value",
            f"Unknown transverse_load {transverse_load!r}.",
            hint="Use 'none' or 'present'.",
        )
    return 0.6 - 0.4 * ratio


def _formula(v, ctx):
    if v["design_basis"] not in ("LRFD", "ASD"):
        raise CalcError("invalid_value", "design_basis must be LRFD or ASD.", hint="Use 'LRFD' or 'ASD'.")
    alpha = 1.0 if v["design_basis"] == "LRFD" else 1.6
    cm = moment_factor(v["transverse_load"], v["end_moment_ratio"])
    load_ratio = alpha * v["required_axial"] / v["euler_load"]
    if load_ratio >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: α·P_r is {load_ratio:.2f} times P_e1, so the member is "
            "past its elastic buckling load. No result is returned.",
            hint="Choose a stiffer member or reduce its unbraced length.",
        )
    raw = cm / (1.0 - load_ratio)
    b1 = max(raw, 1.0)
    out = {"b1": b1, "moment_factor": cm, "load_ratio": load_ratio, "unbounded_b1": raw}
    if v["first_order_moment"] is not None:
        out["amplified_moment"] = b1 * v["first_order_moment"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Multiplier B1 for P-δ effects (AISC 360 appendix 8)",
        version="1.0.0",
        summary=(
            "Amplifier for the moments of a compression member with no relative movement of its ends, by the "
            "approximate second-order analysis of AISC 360 appendix 8. It accounts for the axial force acting "
            "on the member's own curvature: B1 = C_m/(1 − α·P_r/P_e1), not less than 1."
        ),
        keywords=(
            "AISC 360",
            "B1",
            "P-delta",
            "moment amplification",
            "Cm",
            "approximate second-order analysis",
            "appendix 8",
            "beam-column",
            "美标",
            "二阶效应",
            "弯矩放大系数",
            "近似二阶分析",
            "等效弯矩系数",
        ),
        inputs=(
            Param(
                "required_axial",
                "Required axial compression (first-order estimate is allowed).",
                unit="kN",
                symbol="P_r",
                hard_min=0.0,
            ),
            Param(
                "euler_load",
                "Elastic buckling load of the member in the plane of bending with no sway, π²·E·I*/(L_c1)².",
                unit="kN",
                symbol="P_e1",
                **_POS,
            ),
            Param(
                "transverse_load",
                "none: only end moments; present: load between the supports (C_m taken as 1.0).",
                kind="choice",
                choices=("none", "present"),
            ),
            Param(
                "end_moment_ratio",
                "Smaller over larger end moment, positive for reverse curvature, negative for single curvature.",
                unit="1",
                symbol="M_1/M_2",
                default=-1.0,
                default_reason="uniform single-curvature moment, the most severe case",
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param("design_basis", "LRFD or ASD.", kind="choice", choices=("LRFD", "ASD")),
            Param(
                "first_order_moment",
                "First-order moment with the frame held against sway. Optional.",
                unit="kN*m",
                symbol="M_nt",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("b1", "Multiplier B1.", "1", "B_1"),
            Output("amplified_moment", "B1·M_nt, when M_nt is given.", "kN*m", "B_1·M_nt"),
            Output("moment_factor", "Equivalent uniform moment factor.", "1", "C_m", intermediate=True),
            Output("load_ratio", "α·P_r/P_e1.", "1", intermediate=True),
            Output("unbounded_b1", "C_m/(1 − α·P_r/P_e1) before the lower limit of 1.", "1", intermediate=True),
        ),
        formulas=(
            "B_1 = C_m/(1 − α·P_r/P_e1) ≥ 1",
            "C_m = 0.6 − 0.4·(M_1/M_2) without transverse load",
            "C_m = 1.0 with transverse load",
            "α = 1.0 (LRFD),   1.6 (ASD)",
        ),
        assumptions=(
            "The member is braced against sway at both ends in the plane of bending.",
            "P_e1 uses the stiffness required by the method of analysis (reduced in the direct analysis method).",
        ),
        limitations=(
            "Sway moments are amplified by B2 (G-4302), not by B1.",
            "With transverse loading a rational analysis may give C_m below 1.0; this calculation uses 1.0.",
        ),
        sources=(AISC_APP8,),
        related=("mechanical/G-4302", "mechanical/G-4001", "mechanical/G-4303"),
        formula=_formula,
    )
)
