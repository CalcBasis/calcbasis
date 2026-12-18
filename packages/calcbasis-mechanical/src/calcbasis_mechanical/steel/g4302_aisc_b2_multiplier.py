"""mechanical/G-4302 — multiplier B2 for P-Δ effects, AISC 360 appendix 8."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4302"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_APP8 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, appendix 8 (Approximate analysis), "
    "section 8.2.2 (Multiplier B2 for P-Δ effects)",
    publisher="AISC",
    license_status="method_cited",
    note="B2 = 1/(1 − α·P_story/P_e,story) ≥ 1, with P_e,story = R_M·H·L/Δ_H and R_M = 1 − 0.15·(P_mf/P_story). "
    "α = 1.0 (LRFD) or 1.6 (ASD). Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def _formula(v, ctx):
    if v["design_basis"] not in ("LRFD", "ASD"):
        raise CalcError("invalid_value", "design_basis must be LRFD or ASD.", hint="Use 'LRFD' or 'ASD'.")
    alpha = 1.0 if v["design_basis"] == "LRFD" else 1.6
    if v["moment_frame_load"] > v["story_load"]:
        raise CalcError(
            "out_of_scope",
            "The load on moment-frame columns is larger than the total story load.",
            hint="P_mf is the part of P_story carried by columns of moment frames.",
        )
    rm = 1.0 - 0.15 * v["moment_frame_load"] / v["story_load"]
    pe_story = rm * v["story_shear"] * v["story_height"] * 1000.0 / v["story_drift"]
    load_ratio = alpha * v["story_load"] / pe_story
    if load_ratio >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: α·P_story is {load_ratio:.2f} times the elastic "
            "buckling strength of the story, so the story is unstable. No result is returned.",
            hint="Stiffen the lateral system so that the drift under the story shear is smaller.",
        )
    b2 = max(1.0 / (1.0 - load_ratio), 1.0)
    if b2 > 1.5:
        ctx.warn(
            "high_second_order_effect",
            f"B2 = {b2:.2f} is above 1.5: the effective length method is not allowed and the direct analysis "
            "method has to be used (G-4303).",
        )
    out = {"b2": b2, "story_buckling_strength": pe_story, "rm": rm, "load_ratio": load_ratio}
    if v["sway_moment"] is not None:
        out["amplified_moment"] = b2 * v["sway_moment"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Multiplier B2 for P-Δ effects (AISC 360 appendix 8)",
        version="1.0.0",
        summary=(
            "Amplifier for the sway moments and forces of a story by the approximate second-order analysis of "
            "AISC 360 appendix 8. The elastic buckling strength of the story comes from its first-order drift "
            "under the story shear: P_e,story = R_M·H·L/Δ_H, and B2 = 1/(1 − α·P_story/P_e,story)."
        ),
        keywords=(
            "AISC 360",
            "B2",
            "P-Delta",
            "story stiffness method",
            "sway amplification",
            "second-order analysis",
            "appendix 8",
            "story drift",
            "美标",
            "二阶效应",
            "侧移弯矩放大",
            "层刚度法",
            "近似二阶分析",
        ),
        inputs=(
            Param(
                "story_load",
                "Total vertical load carried by the story, including leaning columns.",
                unit="kN",
                symbol="P_story",
                **_POS,
            ),
            Param("story_shear", "Story shear that produces the drift.", unit="kN", symbol="H", **_POS),
            Param("story_height", "Story height.", unit="m", symbol="L", **_POS),
            Param(
                "story_drift",
                "First-order drift of the story under the story shear H.",
                unit="mm",
                symbol="Δ_H",
                **_POS,
            ),
            Param(
                "moment_frame_load",
                "Part of the story load on columns of moment frames (zero for a braced frame).",
                unit="kN",
                symbol="P_mf",
                default=0.0,
                default_reason="braced frame, R_M = 1",
                hard_min=0.0,
            ),
            Param("design_basis", "LRFD or ASD.", kind="choice", choices=("LRFD", "ASD")),
            Param(
                "sway_moment",
                "First-order moment from lateral translation of the frame. Optional.",
                unit="kN*m",
                symbol="M_lt",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("b2", "Multiplier B2.", "1", "B_2"),
            Output("amplified_moment", "B2·M_lt, when M_lt is given.", "kN*m", "B_2·M_lt"),
            Output(
                "story_buckling_strength",
                "Elastic buckling strength of the story.",
                "kN",
                "P_e,story",
                intermediate=True,
            ),
            Output("rm", "Factor for P-δ influence on story stiffness.", "1", "R_M", intermediate=True),
            Output("load_ratio", "α·P_story/P_e,story.", "1", intermediate=True),
        ),
        formulas=(
            "B_2 = 1/(1 − α·P_story/P_e,story) ≥ 1",
            "P_e,story = R_M·H·L/Δ_H",
            "R_M = 1 − 0.15·(P_mf/P_story)",
            "α = 1.0 (LRFD),   1.6 (ASD)",
        ),
        assumptions=(
            "H and Δ_H come from the same first-order analysis with the stiffness required by the method of design.",
            "The required strengths are then M_r = B1·M_nt + B2·M_lt and P_r = P_nt + B2·P_lt.",
        ),
        limitations=(
            "Above B2 = 1.5 the direct analysis method is required.",
            "Not for structures where gravity load is carried by anything other than nominally vertical columns, walls or frames.",
        ),
        sources=(AISC_APP8,),
        related=("mechanical/G-4301", "mechanical/G-4303", "mechanical/G-4305"),
        formula=_formula,
    )
)
