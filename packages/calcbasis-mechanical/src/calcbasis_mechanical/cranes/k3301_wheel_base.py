"""mechanical/K-3301 — wheel base of a bridge crane (IS 807)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import INDIAN, is807, positive

CALC_ID = "mechanical/K-3301"


def _formula(v, ctx):
    span = v["span"]
    least = span / 6.0 if span <= 21.0 else 3.5 if span <= 24.5 else span / 7.0
    base = v["wheel_base"]
    result = {"least_base": least, "least_share": least / span}
    if base is None:
        return result
    if base < least * (1.0 - 1e-9):
        ctx.warn("too_short", "The wheel base is too short for this span. The crane runs skew easily.")
    return result | {"utilization": 100.0 * least / base, "ratio": span / base, "missing": max(least - base, 0.0)}


register(
    Calculation(
        id=CALC_ID,
        name="Wheel base of a bridge crane",
        version="1.0.0",
        summary="Smallest distance between the outer wheels of the end carriage for the span of a bridge crane, by IS 807.",
        keywords=(
            "crane wheel base",
            "end carriage wheel base span ratio",
            "one sixth of the span",
            "one seventh of the span",
            "skewing wheel base",
            "IS 807 24.1",
            "起重机 轴距 跨度",
            "端梁 轮距",
            "大车 轮距 跨度比",
        ),
        inputs=(
            positive("span", "Span of the crane.", "m", "l"),
            positive(
                "wheel_base", "Distance between the outer wheels on one rail, for a check.", "m", "w", required=False
            ),
        ),
        outputs=(
            Output("least_base", "Smallest wheel base.", "m", "w_min"),
            Output("least_share", "Smallest wheel base over span.", "1", "κ"),
            Output("utilization", "Smallest over given wheel base.", "percent", "η"),
            Output("ratio", "Span over given wheel base.", "1", "λ"),
            Output("missing", "Length that is missing.", "m", "Δw"),
        ),
        formulas=(
            "w_min = l/6 for l ≤ 21 m, 3.5 m for 21 m < l ≤ 24.5 m, l/7 for l > 24.5 m",
            "κ = w_min/l, η = w_min/w",
            "λ = l/w, Δw = max(w_min − w, 0)",
        ),
        assumptions=("The wheel base counts between the two wheels that are farthest apart on one rail.",),
        limitations=(
            INDIAN,
            "IS 807 gives no rule between 20 m and 21 m. The page goes on with one sixth of the span, which ends at the 3.5 m of the next range.",
            "Guide rollers, wheel clearance and the side forces from running skew are not part of this rule.",
        ),
        sources=(is807("24, 24.1", "Ratio of crane span to end carriage wheel base."),),
        related=(
            "mechanical/K-1301",
            "mechanical/K-3305",
            "mechanical/K-3302",
        ),
        formula=_formula,
    )
)
