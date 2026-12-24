"""mechanical/R-1406 — Redistribution of support moments (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._aci import (
    FC,
    FY,
    SCOPE_CODES,
    aci318,
    balanced_ratio,
    check_range,
)

CALC_ID = "mechanical/R-1406"


def _formula(v, ctx):
    f, fy, d = v["concrete_strength"], v["yield_strength"], v["effective_depth"]
    check_range("aci318_95", f, fy, CALC_ID)
    ratio = v["steel_area"] / (v["width"] * d)
    pressed = v["compression_steel"] / (v["width"] * d)
    if pressed > ratio * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: compression_steel must not be larger than steel_area.",
            hint="steel_area is the steel in tension at the support.",
        )
    limit = balanced_ratio(f, fy)
    net = ratio - pressed
    ductile = net <= 0.5 * limit * (1.0 + 1e-9)
    allowed = 20.0 * (1.0 - net / limit) if ductile else 0.0
    if not ductile:
        ctx.warn(
            "too_much_steel", "The net steel is above half of the balanced ratio, so the moment must not be changed."
        )
    asked = v["change"]
    used = allowed if asked is None else asked
    if used > allowed * (1.0 + 1e-9):
        ctx.warn("change_too_large", f"The change is above the {allowed:.3g} % that 8.4.1 allows.")
    result = {
        "allowed_change": allowed,
        "reduced_moment": v["support_moment"] * (1.0 - used / 100.0),
        "increased_moment": v["support_moment"] * (1.0 + used / 100.0),
        "steel_ratio": 100.0 * ratio,
        "net_ratio": 100.0 * net,
        "balanced_ratio": 100.0 * limit,
    }
    if v["free_moment"] is not None:
        if v["free_moment"] <= v["support_moment"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: free_moment must be above support_moment.",
                hint="It is the moment in the middle of the same span on simple supports, w·l²/8 for an even load.",
            )
        result["span_moment"] = v["free_moment"] - result["reduced_moment"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Redistribution of support moments (ACI 318-95)",
        version="1.0.0",
        summary="By how much the elastic negative moment at the supports of a continuous beam may be changed, from its steel, and the span moment that follows, to ACI 318-95, 8.4.",
        keywords=(
            "moment redistribution",
            "continuous beam",
            "negative moment",
            "balanced ratio",
            "plastic hinge",
            "ductility",
            "ACI 318",
            "弯矩调幅",
            "支座负弯矩",
            "内力重分布",
            "平衡配筋率",
            "美标连续梁",
        ),
        inputs=(
            positive(
                "support_moment",
                "Negative moment at the support from the elastic analysis, for one loading case. Enter it as positive.",
                "kN*m",
                "M_e",
            ),
            positive(
                "free_moment",
                "Moment in the middle of the span on simple supports for the same loads. Give it when both supports have the same moment.",
                "kN*m",
                "M_0",
                False,
            ),
            positive("width", "Width of the compressed face at the support.", "mm", "b"),
            positive("effective_depth", "Effective depth.", "mm", "d"),
            positive("steel_area", "Steel in tension at the support.", "mm**2", "A_s"),
            zero("compression_steel", "Steel in compression at the support.", "mm**2", "A_s2", "no compression steel"),
            FC,
            FY,
            Param(
                "change",
                "Change of the moment that you want. Leave it out to use the most that is allowed.",
                unit="percent",
                symbol="q",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("allowed_change", "Largest change of the support moment, up or down.", "percent", "q_max"),
            Output("reduced_moment", "Support moment after the reduction.", "kN*m", "M_r"),
            Output("increased_moment", "Support moment after an increase by the same share.", "kN*m", "M_i"),
            Output(
                "span_moment",
                "Moment in the middle of the span after the reduction. Only with free_moment.",
                "kN*m",
                "M_m",
            ),
            Output("steel_ratio", "Steel in tension over b·d.", "percent", "ρ"),
            Output("net_ratio", "The same less the compression steel.", "percent", "ρ_n"),
            Output("balanced_ratio", "Balanced steel ratio.", "percent", "ρ_b"),
        ),
        formulas=(
            "q_max = 20·(1 − ρ_n/ρ_b), 0 for ρ_n > 0.5·ρ_b",
            "ρ = A_s/(b·d), ρ_n = (A_s − A_s2)/(b·d)",
            "ρ_b = 0.85·β_1·f_ck/f_yk·87000/(87000 + f_yk), f_yk in psi",
            "β_1 = 0.85 − 0.05·(f_ck − 4000)/1000, 0.65 to 0.85, f_ck in psi",
            "M_r = M_e·(1 − q/100), M_i = M_e·(1 + q/100)",
            "M_m = M_0 − M_r",
        ),
        assumptions=(
            "The compressed face of the support section is a rectangle.",
            "Both supports of the span have the same moment when free_moment is used.",
        ),
        limitations=(
            SCOPE_CODES,
            "Only for moments from an elastic analysis. Moments from the coefficients of 8.3.3 must not be changed.",
            "Use the changed support moment for every other section of the span too.",
            "Not for prestressed members, which follow 18.10.4.",
        ),
        sources=(
            aci318("8.4", "Redistribution of negative moments."),
            aci318("8.4.3", "Balanced steel ratio."),
        ),
        related=(
            "mechanical/R-1405",
            "mechanical/R-1403",
            "mechanical/R-1404",
        ),
        formula=_formula,
    )
)
