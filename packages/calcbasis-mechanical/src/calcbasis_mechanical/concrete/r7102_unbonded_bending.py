"""mechanical/R-7102 — Stress and bending strength with unbonded tendons (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    BARS,
    CONCRETE_GRADE,
    STEEL,
    TOP_FLANGE,
    flanges,
    limit_depth,
)
from ._prestress import (
    CONCRETE,
    DESIGN_STRENGTH,
    SCOPE,
    bending,
    gb50010,
    jgj92,
    need_together,
)

CALC_ID = "mechanical/R-7102"


def _formula(v, ctx):
    if v["effective_stress"] >= v["design_strength"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the effective stress must be below the design strength.",
            hint="Take off all losses.",
        )
    b, h = v["width"], v["height"]
    wide, thick, _, _ = flanges({**v, "tension_flange_width": None, "tension_flange_height": None}, CALC_ID)
    fc, fy = CONCRETE[v["concrete"]][0], STEEL[v["steel"]][1]
    level, bar_level = h - v["tendon_edge"], h - v["bar_edge"]
    if min(level, bar_level) <= thick:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the steel lies outside the section or in the flange.",
            hint="Check height and the distances of the steel.",
        )
    pull = v["effective_stress"] * v["tendon_area"] + fy * v["bar_area"]
    if pull > fc * wide * thick:
        index = (pull - fc * (wide - b) * thick) / (fc * b * level)
    else:
        index = pull / (fc * wide * level)
    used = index if v["mean_index"] is None else v["mean_index"]
    if used > 0.4 * (1.0 + 1e-9):
        ctx.warn("index_too_large", "The steel index should not be above 0.4. Use a larger section or less steel.")
    loaded, whole = v["loaded_length"], v["tendon_length"]
    if not need_together(
        CALC_ID, "Both belong to a tendon over several spans.", loaded_length=loaded, tendon_length=whole
    ):
        loaded = whole = 1.0
    if loaded > whole * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the loaded length cannot be above the tendon length.",
            hint="Add only the spans with live load.",
        )
    raw = (240.0 - 335.0 * used) * (0.45 + 5.5 * h / 1e3 / v["span"]) * loaded / whole
    gain = max(raw, 50.0 if v["three_spans"] == "yes" else 0.0)
    stress = min(v["effective_stress"] + gain, v["design_strength"])
    result = {"tendon_stress": stress, "stress_gain": gain, "steel_index": index}
    result.update(
        bending(
            CALC_ID,
            ctx,
            v["concrete"],
            h,
            (b, wide, thick),
            (fy * v["bar_area"], v["bar_edge"]),
            (stress * v["tendon_area"], v["tendon_edge"]),
            (0.0, 0.0),
            (0.0, 0.0),
            limit_depth(v["concrete"], v["steel"]),
        )
    )
    if v["member"] == "slab":
        least = 0.002 * b * h
    else:
        least = max(stress * level * v["tendon_area"] / (3.0 * fy * bar_level), 0.003 * b * h)
    result["least_bar_area"] = least
    if v["bar_area"] < least * (1.0 - 1e-9):
        ctx.warn("too_few_bars", f"The plain bars are below the smallest area of {least:.4g} mm² (10.1.15).")
    if v["moment"] is not None:
        result["utilization"] = 100.0 * v["moment"] / result["moment_strength"]
        if v["moment"] > result["moment_strength"] * (1.0 + 1e-9):
            ctx.warn("overloaded", "The moment is above the bending strength.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stress and bending strength with unbonded tendons (GB/T 50010)",
        version="1.0.0",
        summary="Stress that an unbonded tendon reaches at failure to GB/T 50010, 10.1.14, the bending strength with it, and the smallest area of plain bars of 10.1.15.",
        keywords=(
            "unbonded tendon",
            "stress at failure",
            "bending strength",
            "post-tensioned slab",
            "minimum bonded reinforcement",
            "JGJ 92",
            "GB/T 50010",
            "无粘结预应力",
            "应力设计值",
            "综合配筋特征值",
            "最小普通钢筋",
        ),
        inputs=(
            positive(
                "moment",
                "Design moment, with the secondary moment of a continuous member (mechanical/R-7111).",
                "kN*m",
                "M",
                False,
            ),
            Param(
                "member",
                "beam: beams. slab: one-way slabs, for a strip of the width you enter.",
                kind="choice",
                choices=("beam", "slab"),
            ),
            positive("width", "Width of the section, or of its web.", "mm", "b"),
            positive("height", "Height of the section.", "mm", "h"),
            *TOP_FLANGE,
            CONCRETE_GRADE,
            positive("tendon_area", "Area of the tendons in the tension zone.", "mm**2", "A_p"),
            not_negative("tendon_edge", "Distance from the centre of these tendons to the pulled edge.", "mm", "a_p"),
            positive("effective_stress", "Stress of the tendon after all losses (mechanical/R-7007).", "MPa", "σ_pe"),
            DESIGN_STRENGTH,
            positive("bar_area", "Area of the plain bars in the tension zone.", "mm**2", "A_s"),
            not_negative("bar_edge", "Distance from the centre of these bars to the pulled edge.", "mm", "a_s"),
            BARS,
            positive("span", "Span for the calculation.", "m", "l_0"),
            Param(
                "three_spans",
                "Whether the member runs over three or more spans. The gain is then at least 50 MPa.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="one or two spans",
            ),
            positive(
                "tendon_length",
                "Length of the tendon between its two anchors, for a tendon over several spans.",
                "m",
                "l_1",
                False,
            ),
            positive("loaded_length", "Sum of the spans that carry live load in the worst case.", "m", "l_2", False),
            positive(
                "mean_index",
                "Mean steel index of the sections at the supports and at midspan, for continuous members.",
                "1",
                "ξ_pm",
                False,
            ),
        ),
        outputs=(
            Output("tendon_stress", "Design stress of the unbonded tendon at failure.", "MPa", "σ_pu"),
            Output("stress_gain", "Gain of stress above the effective stress.", "MPa", "Δσ_p"),
            Output("steel_index", "Steel index of this section.", "1", "ξ_p"),
            Output("moment_strength", "Bending strength.", "kN*m", "M_u"),
            Output("pressed_depth", "Depth of the pressed zone.", "mm", "x"),
            Output("relative_depth", "Depth of the pressed zone over the effective depth.", "1", "ξ"),
            Output("limit_ratio", "Largest value of this ratio.", "1", "ξ_b"),
            Output(
                "effective_depth", "Distance from the pressed edge to the centre of the pull in all steel.", "mm", "h_0"
            ),
            Output("least_bar_area", "Smallest area of plain bars.", "mm**2", "A_smin"),
            Output("utilization", "Moment over the bending strength.", "percent", "η"),
        ),
        formulas=(
            "ξ_p = (σ_pe·A_p + f_y·A_s)/(f_c·b·h_p), h_p = h − a_p",
            "Pressed zone below the flange: ξ_p = [σ_pe·A_p + f_y·A_s − f_c·(b'_f − b)·h'_f]/(f_c·b·h_p)",
            "Δσ_p = (240 − 335·ξ_p)·(0.45 + 5.5·h/l_0)·l_2/l_1, with ξ_pm in place of ξ_p if given",
            "Δσ_p ≥ 50 MPa with three or more spans, else ≥ 0",
            "σ_pu = σ_pe + Δσ_p ≤ f_py",
            "α_1·f_c·A_c(x) = f_y·A_s + σ_pu·A_p, ξ = x/h_0 ≤ ξ_b = β_1/[1 + f_y/(E_s·ε_cu)]",
            "M_u = α_1·f_c·S_c(x), S_c is the first moment of the pressed area about the centre of the pull at h_0",
            "Slab: A_smin = 0.002·b·h",
            "Beam: A_smin = max[σ_pu·h_p·A_p/(3·f_y·h_s), 0.003·b·h], h_s = h − a_s",
            "η = M/M_u",
        ),
        assumptions=("The tendon slides freely in its cover, so its stress is the same over the whole length.",),
        limitations=(
            SCOPE,
            "While the pressed zone stays in the flange, the index uses the width of the flange, as for a rectangle of that width.",
            "Beams of the first crack class whose tendons carry at least 75 % of the moment need the bars of 0.003·b·h and those of the strength only (10.1.15).",
            "Two-way flat plates on columns have their own rules for plain bars (10.1.16).",
        ),
        sources=(
            gb50010("10.1.14", "Stress of unbonded tendons."),
            gb50010("10.1.15", "Smallest area of plain bars."),
            gb50010("6.2.10, 6.2.11", "Bending strength."),
            jgj92("5.1.12", "The same rules for unbonded strands."),
        ),
        related=(
            "mechanical/R-7101",
            "mechanical/R-7007",
            "mechanical/R-7208",
        ),
        formula=_formula,
    )
)
