"""mechanical/G-7102 — edge and intermediate stiffeners of cold-formed compression elements, IS 801:1975."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._is801 import KSC, POS, SP_6_5, effective_ratio, is_801, refuse, width_limit, yield_param

CALC_ID = "mechanical/G-7102"
LIMITS = {"simple_lip": 60.0, "other_edge": 90.0, "intermediate": 500.0}


def _formula(v, ctx):
    kind, t = v["stiffener"], v["thickness"]
    ratio, fy = v["flat_width"] / t, v["yield_strength"] / KSC
    if ratio > LIMITS[kind]:
        raise refuse(
            CALC_ID,
            "out_of_scope",
            f"w/t = {ratio:.1f} is above the limit {LIMITS[kind]:.0f} of 5.2.3 for this stiffener.",
            "Use a stronger kind of stiffener or a thicker sheet.",
        )
    if v["lip_depth"] is not None and kind != "simple_lip":
        raise refuse(
            CALC_ID,
            "invalid_input",
            "lip_depth is only for a simple lip.",
            "Enter stiffener_inertia for other stiffeners.",
        )
    inside = max(0.0, ratio**2 - 281_200.0 / fy)
    inertia = max(1.83 * math.sqrt(inside), 9.2) * t**4 * (2.0 if kind == "intermediate" else 1.0)
    out = {"required_inertia": inertia, "flat_width_ratio": ratio}
    use = None
    if kind == "simple_lip":
        depth = max(2.8 * inside ** (1.0 / 6.0), 4.8) * t
        out["required_lip_depth"] = depth
        if v["lip_depth"] is not None:
            use = depth / v["lip_depth"]
    if v["stiffener_inertia"] is not None:
        use = max(use or 0.0, inertia / v["stiffener_inertia"])
    if use is not None:
        out["utilization"] = use
        if use > 1.0:
            ctx.warn("stiffener_too_weak", "The stiffener is too small, so the element counts as unstiffened there.")

    stress = 0.6 * fy if v["stress"] is None else v["stress"] / KSC
    if stress > fy:
        raise refuse(CALC_ID, "invalid_input", "the stress is above the yield point.", "Check the stress and its unit.")
    limit = width_limit(stress)
    effective = effective_ratio(ratio, stress) - 0.10 * max(0.0, ratio - 60.0)
    if effective <= 0.0:
        raise refuse(
            CALC_ID,
            "out_of_scope",
            "the reduction of 5.2.1.2 leaves no effective width.",
            "Use more stiffeners or a thicker sheet.",
        )
    fraction = effective / ratio
    if ratio <= 60.0:
        alpha = 1.0
    elif ratio <= 90.0:
        alpha = 3.0 - 2.0 * fraction - (1.0 - fraction) * ratio / 30.0
    else:
        alpha = fraction
    if kind == "intermediate" and ratio > limit:
        ctx.warn(
            "few_stiffeners_effective",
            "w/t between the stiffeners is above the fully effective limit: count only the two stiffeners next to the "
            "webs, or only one between a web and an edge stiffener.",
        )
    out |= {"effective_width": effective * t, "stiffener_area_factor": alpha, "ratio_limit": limit}
    if v["stiffener_area"] is not None:
        out["effective_stiffener_area"] = alpha * v["stiffener_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lips and stiffeners of cold-formed elements (IS 801)",
        version="1.0.0",
        summary=(
            "Minimum depth of a simple lip and minimum moment of inertia of an edge or intermediate stiffener of a "
            "cold-formed compression element, with the effective stiffener area, by the Indian standard IS 801:1975."
        ),
        keywords=(
            "IS 801 lip depth",
            "minimum lip depth cold-formed channel",
            "edge stiffener moment of inertia light gauge steel",
            "intermediate stiffener cold-formed",
            "simple lip stiffened flange",
            "multiple stiffened element",
            "冷弯型钢 卷边 最小高度",
            "边缘加劲 中间加劲 惯性矩",
        ),
        inputs=(
            Param(
                "stiffener",
                "simple_lip: lip bent at a right angle. other_edge: another edge stiffener. intermediate: stiffener "
                "within the element.",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param(
                "flat_width",
                "Flat width of the element, or of the sub-element between stiffeners.",
                unit="mm",
                symbol="w",
                **POS,
            ),
            Param("thickness", "Base steel thickness without coating.", unit="mm", symbol="t", **POS),
            yield_param(),
            Param("lip_depth", "Overall depth of the lip provided.", unit="mm", symbol="d_L", required=False, **POS),
            Param(
                "stiffener_inertia",
                "Moment of inertia of the stiffener provided, about its own centroid parallel to the element.",
                unit="mm^4",
                symbol="I_s",
                required=False,
                **POS,
            ),
            Param("stiffener_area", "Full area of the stiffener.", unit="mm^2", symbol="A_st", required=False, **POS),
            Param(
                "stress",
                "Compressive stress in the element for the effective width. Left out, 0.6 F_y is used.",
                unit="MPa",
                symbol="f",
                required=False,
                **POS,
            ),
        ),
        outputs=(
            Output("required_inertia", "Minimum moment of inertia of the stiffener.", "mm^4", "I_min"),
            Output("required_lip_depth", "Minimum overall depth of a simple lip.", "mm", "d_min"),
            Output("utilization", "Required over provided size.", "1", "U"),
            Output("effective_width", "Effective width of the element beside the stiffener.", "mm", "b_e"),
            Output("effective_stiffener_area", "Effective area of the stiffener.", "mm^2", "A_ef"),
            Output("stiffener_area_factor", "Effective over full stiffener area.", "1", "α", intermediate=True),
            Output("flat_width_ratio", "Flat-width ratio.", "1", "w/t", intermediate=True),
            Output(
                "ratio_limit", "Ratio up to which the element is fully effective.", "1", "w/t,lim", intermediate=True
            ),
        ),
        formulas=(
            "I_min = 1.83·t⁴·√[(w/t)² − 281200/F_y] ≥ 9.2·t⁴",
            "d_min = 2.8·t·[(w/t)² − 281200/F_y]^(1/6) ≥ 4.8·t",
            "α = 3 − 2b_e/w − (1/30)·(1 − b_e/w)·(w/t)",
            "A_ef = α·A_st",
        ),
        assumptions=(
            "F_y in the formulas is in kgf/cm²; the calculation converts it.",
            "An intermediate stiffener needs twice I_min.",
            "The factor α applies for w/t from 60 to 90. It is 1 below 60 and b_e/w above 90.",
        ),
        limitations=(
            "The number of intermediate stiffeners that count (5.2.2.2) is given as a warning only.",
            "The equivalent thickness of a closely stiffened element (5.2.2.2 c) is not covered.",
            "This is the allowable stress method of 1975, not the current AISI S100.",
        ),
        sources=(is_801("5.2.1.2, 5.2.2, 5.2.3"), SP_6_5),
        related=("mechanical/G-7101", "mechanical/G-7003"),
        formula=_formula,
    )
)
