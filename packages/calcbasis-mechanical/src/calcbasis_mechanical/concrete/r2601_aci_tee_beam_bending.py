"""mechanical/R-2601 — Bending strength of a T-beam with its steel limits (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._aci import (
    BENDING,
    FC,
    FY,
    PSI,
    SCOPE_CODES,
    aci318,
    aci_beta,
    balanced,
    check_range,
)
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-2601"


def block_depth(area, fy, f, web, flange, thickness):
    """Depth a of the stress block for a steel area at yield, mm."""
    pull = area * fy / (0.85 * f)
    if pull <= flange * thickness or flange == web:
        return pull / flange
    return (pull - (flange - web) * thickness) / web


def moment(area, fy, f, web, flange, thickness, d):
    """Nominal moment in N·mm for a steel area at yield."""
    a = block_depth(area, fy, f, web, flange, thickness)
    if flange == web or a <= thickness:
        return 0.85 * f * flange * a * (d - a / 2.0)
    return 0.85 * f * (web * a * (d - a / 2.0) + (flange - web) * thickness * (d - thickness / 2.0))


def _formula(v, ctx):
    f, fy, d, web = v["concrete_strength"], v["yield_strength"], v["effective_depth"], v["width"]
    check_range("aci318_95", f, fy, CALC_ID)
    whole = need_together(
        CALC_ID,
        "Give flange_width and flange_thickness together, or leave both out for a rectangle.",
        flange_width=v["flange_width"],
        flange_thickness=v["flange_thickness"],
    )
    wide, thick = (v["flange_width"], v["flange_thickness"]) if whole else (web, 0.0)
    if whole and (wide < web or thick >= d):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the flange must be at least as wide as the web and thinner than the effective depth.",
            hint="flange_width is the whole width with the web.",
        )
    pulled = v["flange_side"] == "tension"
    flange, thickness = (web, 0.0) if pulled else (wide, thick)
    x = balanced(fy) * d
    a_balanced = aci_beta(f) * x
    pressed = (
        flange * a_balanced
        if a_balanced <= thickness or flange == web
        else web * a_balanced + (flange - web) * thickness
    )
    largest = 0.75 * 0.85 * f * pressed / fy
    area = v["steel_area"]
    counted = min(area, largest)
    if area > largest * (1.0 + 1e-9):
        ctx.warn(
            "too_much_steel",
            "The steel is above 0.75 of the balanced steel. Only this part is counted, and 10.3.3 does not allow more.",
        )
    a = block_depth(counted, fy, f, web, flange, thickness)
    strength = moment(counted, fy, f, web, flange, thickness, d)
    needed = None
    aim = v["moment"] * 1e6 / BENDING
    if aim <= moment(largest, fy, f, web, flange, thickness, d) * (1.0 + 1e-12):
        low, high = 0.0, largest
        for _ in range(100):
            middle = (low + high) / 2.0
            if moment(middle, fy, f, web, flange, thickness, d) < aim:
                low = middle
            else:
                high = middle
        needed = high
    root = math.sqrt(f / PSI) * PSI
    least = max(3.0 * root, 200.0 * PSI) / fy * web * d
    if pulled and v["determinate"] == "yes":
        least = min(6.0 * root / fy * web * d, max(3.0 * root, 200.0 * PSI) / fy * wide * d)
    waived = needed is not None and area >= 4.0 / 3.0 * needed * (1.0 - 1e-9)
    if area < least * (1.0 - 1e-9) and not waived:
        ctx.warn(
            "too_little_steel",
            "The steel is below the minimum of 10.5 and below 4/3 of the steel that the moment needs.",
        )
    use = 100.0 * v["moment"] * 1e6 / (BENDING * strength)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("moment_too_high", f"The moment uses {use:.4g} % of the design strength.")
    result = {
        "utilization": use,
        "design_strength": BENDING * strength / 1e6,
        "block_depth": a,
        "neutral_axis": a / aci_beta(f),
        "least_steel": least,
        "largest_steel": largest,
        "block_factor": aci_beta(f),
    }
    if needed is not None:
        result["needed_steel"] = needed
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bending strength of a T-beam with its steel limits (ACI 318-95)",
        version="1.0.0",
        summary="Design moment of a T-beam or rectangular beam with tension steel, the steel it needs, and the smallest and largest steel area, to ACI 318-95, 10.2, 10.3 and 10.5.",
        keywords=(
            "T-beam",
            "flanged beam",
            "bending strength",
            "minimum steel",
            "maximum steel",
            "stress block",
            "balanced steel",
            "ACI 318",
            "T形梁受弯",
            "美标梁",
            "最小配筋",
            "最大配筋率",
            "等效矩形应力",
            "翼缘",
        ),
        inputs=(
            positive("moment", "Factored bending moment.", "kN*m", "M_u"),
            positive("width", "Width of the web.", "mm", "b_w"),
            positive(
                "flange_width",
                "Effective width of the flange (8.10). Leave it out for a rectangle.",
                "mm",
                "b_f",
                False,
            ),
            positive("flange_thickness", "Thickness of the flange.", "mm", "h_f", False),
            Param(
                "flange_side",
                "Side of the flange: compression or tension.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="usual in the span",
            ),
            Param(
                "determinate",
                "With the flange in tension: whether the beam is statically determinate, such as a cantilever. It then needs more least steel (10.5.2).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="continuous beams",
            ),
            positive("effective_depth", "Effective depth.", "mm", "d"),
            positive("steel_area", "Area of the tension bars.", "mm**2", "A_s"),
            FC,
            FY,
        ),
        outputs=(
            Output("utilization", "Moment over the design moment.", "percent", "η"),
            Output("design_strength", "Design moment with φ = 0.90.", "kN*m", "φM_n"),
            Output(
                "needed_steel",
                "Steel area that the moment needs. Left out when the section is too small.",
                "mm**2",
                "A_r",
            ),
            Output("least_steel", "Smallest steel area.", "mm**2", "A_min"),
            Output("largest_steel", "Largest steel area, 0.75 of the balanced one.", "mm**2", "A_max"),
            Output("block_depth", "Depth of the stress block.", "mm", "a"),
            Output("neutral_axis", "Depth of the neutral axis.", "mm", "c"),
            Output("block_factor", "Depth of the block over the depth of the neutral axis.", "1", "β_1"),
        ),
        formulas=(
            "a = A_s·f_yk/(0.85·f_ck·b_f) for a ≤ h_f",
            "else a = [A_s·f_yk/(0.85·f_ck) − (b_f − b_w)·h_f]/b_w",
            "φM_n = 0.90·0.85·f_ck·[b_w·a·(d − a/2) + (b_f − b_w)·h_f·(d − h_f/2)] for a > h_f",
            "φM_n = 0.90·0.85·f_ck·b_f·a·(d − a/2) for a ≤ h_f",
            "c = a/β_1, β_1 = 0.85 − 0.05·(f_ck − 4000)/1000, 0.65 to 0.85, f_ck in psi",
            "A_max = 0.75·A_b, A_b at c = 87000/(87000 + f_yk)·d, f_yk in psi",
            "A_min = 3·√f_ck/f_yk·b_w·d ≥ 200·b_w·d/f_yk, in psi",
            "flange in tension, determinate: A_min = 6·√f_ck/f_yk·b_w·d or the line above with b_f",
        ),
        assumptions=(
            "Plane sections stay plane, and concrete carries no tension.",
            "The bars yield, as they do below the balanced steel.",
        ),
        limitations=(
            SCOPE_CODES,
            "Compression steel is not counted.",
            "For a rectangle with several codes side by side see C-1404.",
            "A least steel area is not needed where the steel is at least 4/3 of what the moment needs (10.5.3).",
        ),
        sources=(
            aci318("10.2", "Stress block."),
            aci318("10.3.3", "Largest steel area."),
            aci318("10.5", "Smallest steel area."),
            aci318("9.3.2.1", "Strength reduction factor."),
        ),
        related=(
            "mechanical/C-1404",
            "mechanical/R-1410",
            "mechanical/R-2602",
            "mechanical/R-2605",
        ),
        formula=_formula,
    )
)
