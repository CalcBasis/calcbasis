"""mechanical/G-4304 — limits for the effective length and first-order analysis methods, AISC 360 appendix 7."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4304"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_A7 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, appendix 7 (alternative methods "
    "of design for stability), sections 7.2 and 7.3",
    publisher="AISC",
    license_status="method_cited",
    note="Both alternative methods require the ratio of maximum second-order drift to maximum first-order "
    "drift (B_2) to be 1.5 or less in every story. The first-order analysis method also requires α·P_r "
    "≤ 0.08·P_e, P_e = π²·E·I/L², in nominally horizontal members of moment frames subjected to bending "
    "(A-7-1), and α·P_r ≤ 0.5·P_ns in all members whose flexural stiffness contributes to lateral "
    "stability, and applies an additional lateral load N_i = 2.1·α·(Δ/L)·Y_i ≥ 0.0042·Y_i at each "
    "level. α = 1.0 (LRFD) or 1.6 (ASD). Method cited; text not reproduced. Checked against the text of "
    "ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)

DRIFT_LIMIT = 1.5
AXIAL_LIMIT = 0.5
BEAM_LIMIT = 0.08


def _formula(v, ctx):
    alpha = 1.0 if v["design_basis"] == "LRFD" else 1.6
    ratio = v["drift_ratio"]
    out = {"drift_limit": DRIFT_LIMIT, "drift_margin": DRIFT_LIMIT / ratio, "alpha": alpha}
    drift_ok = ratio <= DRIFT_LIMIT + 1e-9
    out["effective_length_method_permitted"] = 1.0 if drift_ok else 0.0
    if not drift_ok:
        ctx.warn(
            "direct_analysis_required",
            f"Δ_2nd/Δ_1st = {ratio:.2f} is above 1.5: neither alternative method is permitted; use the direct "
            "analysis method (G-4303).",
        )
    beam_ok = None
    if (v["beam_axial"] is None) != (v["beam_euler_load"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: beam_axial and beam_euler_load go together; one was given without the other.",
            hint="Give both to check the beams of the moment frames, or neither.",
        )
    if v["beam_axial"] is not None:
        out["beam_axial_ratio"] = alpha * v["beam_axial"] / v["beam_euler_load"]
        beam_ok = out["beam_axial_ratio"] <= BEAM_LIMIT + 1e-9
    pr, pns = v["required_axial"], v["yield_axial"]
    if pr is not None and pns is not None:
        out["axial_ratio"] = alpha * pr / pns
        axial_ok = out["axial_ratio"] <= AXIAL_LIMIT + 1e-9
        out["first_order_method_permitted"] = 1.0 if (drift_ok and axial_ok and beam_ok is not False) else 0.0
        if drift_ok and not axial_ok:
            ctx.warn(
                "first_order_method_not_permitted",
                f"α·P_r/P_ns = {out['axial_ratio']:.2f} is above 0.5: the first-order analysis method is not permitted.",
            )
        if drift_ok and axial_ok and beam_ok is None:
            ctx.warn(
                "beam_axial_not_checked",
                "The first-order method also needs α·P_r ≤ 0.08·P_e in the beams of moment frames (A-7-1). Give "
                "beam_axial and beam_euler_load to check it.",
            )
    if drift_ok and beam_ok is False:
        ctx.warn(
            "beam_axial_too_large",
            f"α·P_r/P_e = {out['beam_axial_ratio']:.3f} in a beam is above 0.08: the first-order analysis method is "
            "not permitted.",
        )
    if v["first_order_drift"] is not None:
        out["notional_coefficient"] = max(2.1 * alpha * v["first_order_drift"], 0.0042)
        if v["gravity_load"] is not None:
            out["additional_lateral_load"] = out["notional_coefficient"] * v["gravity_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Limits for the effective length and first-order analysis methods (AISC 360 appendix 7)",
        version="2.0.0",
        summary=(
            "Tells whether the two alternatives to the direct analysis method may be used, by AISC 360 "
            "appendix 7. The effective length method needs the ratio of second-order to first-order drift to "
            "be 1.5 or less in every story. The first-order analysis method needs the same, α·P_r ≤ 0.5·P_ns "
            "in the members that provide lateral stability and α·P_r ≤ 0.08·P_e in the beams of moment "
            "frames, and adds a lateral load N_i = 2.1·α·(Δ/L)·Y_i, at least 0.0042·Y_i, at each level."
        ),
        keywords=(
            "AISC 360",
            "appendix 7",
            "effective length method",
            "first-order analysis method",
            "second-order drift ratio",
            "B2 limit 1.5",
            "notional load 0.0042",
            "LRFD",
            "ASD",
            "美标",
            "有效长度法",
            "一阶分析法",
            "二阶侧移比",
            "稳定设计方法",
        ),
        inputs=(
            Param(
                "drift_ratio",
                "Largest ratio of second-order drift to first-order drift over all stories, under LRFD "
                "combinations or 1.6 times ASD combinations, with unreduced stiffness. It may be taken as B_2 (G-4302).",
                symbol="Δ_2nd/Δ_1st",
                hard_min=1.0,
                soft_max=3.0,
                range_reason="Frames with a ratio above 3 are very flexible; check the analysis.",
            ),
            Param(
                "design_basis",
                "LRFD: α = 1.0. ASD: α = 1.6. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "required_axial",
                "Largest required axial compressive strength among members whose flexural stiffness contributes "
                "to lateral stability. Optional; needed for the first-order method.",
                unit="kN",
                symbol="P_r",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "yield_axial",
                "Cross-section compressive strength of that member: F_y·A_g, or F_y·A_e with slender elements. "
                "Optional; needed for the first-order method.",
                unit="kN",
                symbol="P_ns",
                required=False,
                **_POS,
            ),
            Param(
                "beam_axial",
                "Required axial compressive strength of a nominally horizontal moment-frame member subjected to "
                "bending, the one with the largest P_r/P_e. Optional; needed for the first-order method.",
                unit="kN",
                symbol="P_r,b",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "beam_euler_load",
                "π²·E·I/L² of that member, with I in the plane of bending and L its laterally unbraced length. "
                "Optional; goes with beam_axial.",
                unit="kN",
                symbol="P_e",
                required=False,
                **_POS,
            ),
            Param(
                "first_order_drift",
                "Largest first-order interstory drift ratio Δ/L over all stories, to get the additional lateral "
                "load of the first-order method. Optional.",
                symbol="Δ/L",
                required=False,
                hard_min=0.0,
                soft_max=0.05,
                range_reason="Drift ratios above 1/20 are far outside normal building frames.",
            ),
            Param(
                "gravity_load",
                "Gravity load applied at the level, Y_i, from the LRFD or ASD combination. Optional.",
                unit="kN",
                symbol="Y_i",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "effective_length_method_permitted",
                "1 when the drift ratio allows the effective length method, 0 when not.",
                "1",
            ),
            Output(
                "first_order_method_permitted",
                "1 when the drift ratio and the axial limits allow the first-order analysis method, 0 when "
                "not (when the column axial forces are given). The beam limit counts when beam_axial and "
                "beam_euler_load are given.",
                "1",
            ),
            Output("axial_ratio", "α·P_r/P_ns; the limit is 0.5.", "1"),
            Output("beam_axial_ratio", "α·P_r/P_e of the moment-frame beam; the limit is 0.08.", "1"),
            Output("notional_coefficient", "N_i/Y_i for the first-order method.", "1", "N_i/Y_i"),
            Output("additional_lateral_load", "N_i at the level, when Y_i is given.", "kN", "N_i"),
            Output("drift_margin", "1.5 divided by the drift ratio; 1.0 or more passes.", "1", intermediate=True),
            Output("drift_limit", "Limit on the drift ratio.", "1", intermediate=True),
            Output("alpha", "α: 1.0 for LRFD, 1.6 for ASD.", "1", "α", intermediate=True),
        ),
        formulas=(
            "Δ_2nd/Δ_1st ≤ 1.5 in all stories (both methods)",
            "α·P_r ≤ 0.5·P_ns in members that provide lateral stability (first-order analysis method)",
            "α·P_r ≤ 0.08·P_e, P_e = π²·E·I/L², in beams of moment frames (first-order analysis method)",
            "N_i = 2.1·α·(Δ/L)·Y_i ≥ 0.0042·Y_i",
        ),
        assumptions=(
            "The structure supports gravity loads mainly through nominally vertical columns, walls or frames.",
            "The drift ratio is found with nominal (unreduced) stiffness.",
        ),
        limitations=(
            "Only the limits and the additional lateral load are evaluated. The first-order method also "
            "requires the non-sway amplifier B_1 on beam-column moments (G-4301), and the effective length "
            "method needs K factors (G-2502) and notional loads in gravity-only combinations.",
        ),
        sources=(AISC_A7,),
        related=("mechanical/G-4302", "mechanical/G-4303", "mechanical/G-4301", "mechanical/G-2502"),
        formula=_formula,
    )
)
