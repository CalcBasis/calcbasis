"""mechanical/Y-9302 — control limits of p and np charts."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NIST_SHARES, need, reject_unused, scope_error

CALC_ID = "mechanical/Y-9302"


def _formula(v, ctx):
    n = v["sample_size"]
    if v["mean_share"] is not None:
        reject_unused(CALC_ID, v, ("defectives", "samples"), "a given share")
        p = v["mean_share"] / 100.0
    else:
        need(CALC_ID, v, ("defectives", "samples"), "a chart without mean_share")
        p = v["defectives"] / (v["samples"] * n)
    if not 0.0 < p < 1.0:
        raise scope_error(
            CALC_ID, "the mean share must be above 0 and below 100 %.", "Without defectives there is no chart."
        )
    band = v["limit_width"] * math.sqrt(p * (1.0 - p) / n)
    high, low = min(1.0, p + band), max(0.0, p - band)
    if n * p < 5.0:
        ctx.warn("few_defectives", "Less than 5 defectives per sample on average: the normal limits are poor.")
    out = {
        "centre": 100.0 * p,
        "upper_share": 100.0 * high,
        "lower_share": 100.0 * low,
        "centre_number": n * p,
        "upper_number": n * high,
        "lower_number": n * low,
        "size_for_lower_limit": v["limit_width"] ** 2 * (1.0 - p) / p,
    }
    if v["found"] is not None:
        if v["found"] > n:
            raise scope_error(CALC_ID, "more defectives than pieces in the sample.", "Check found.")
        inside = n * low <= v["found"] <= n * high
        out["signal"] = 0 if inside else 1
        if not inside:
            ctx.warn("out_of_control", "The new sample is outside a control limit: look for a cause.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Control limits of p and np charts",
        version="1.0.0",
        summary="Three-sigma limits for the share and the number of defective pieces in samples of one size, from a known share or from earlier samples.",
        keywords=(
            "p chart",
            "np chart",
            "fraction defective",
            "control limits",
            "attributes chart",
            "不合格品率",
            "p控制图",
            "np控制图",
            "不良率",
        ),
        inputs=(
            Param("sample_size", "Pieces per sample.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "mean_share",
                "Known or standard share of defectives.",
                unit="percent",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "defectives",
                "Defectives in all earlier samples together.",
                symbol="ΣD",
                required=False,
                hard_min=0.0,
                whole=True,
            ),
            Param("samples", "Number of these samples.", symbol="m", required=False, hard_min=1.0, whole=True),
            Param(
                "found", "Defectives in a new sample to check.", symbol="D_i", required=False, hard_min=0.0, whole=True
            ),
            Param(
                "limit_width",
                "Width of the limits in standard deviations.",
                symbol="k",
                required=False,
                default=3.0,
                default_reason="three-sigma limits",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=6.0,
            ),
        ),
        outputs=(
            Output("centre", "Mean share.", "percent", "p_m"),
            Output("upper_share", "Upper limit of the share.", "percent", "U_p"),
            Output("lower_share", "Lower limit of the share.", "percent", "L_p"),
            Output("centre_number", "Mean number per sample.", "1", "N_m"),
            Output("upper_number", "Upper limit of the number.", "1", "U_n"),
            Output("lower_number", "Lower limit of the number.", "1", "L_n"),
            Output("signal", "1 when the new sample is outside the limits, else 0.", "1", "k_s"),
            Output("size_for_lower_limit", "Sample size above which there is a lower limit.", "1", "n_L"),
        ),
        formulas=(
            "p_m = ΣD/(m·n)",
            "U_p, L_p = p_m ± k·√(p_m·(1 − p_m)/n)",
            "U_n, L_n = n·U_p, n·L_p",
            "n_L = k²·(1 − p_m)/p_m",
        ),
        assumptions=(
            "Pieces are good or bad independently of each other.",
            "All samples have the same size.",
        ),
        limitations=(
            "A point below the lower limit is also a signal: better quality or a fault of the inspection.",
            "With a few defects in a million the chart needs very large samples; measure instead of counting.",
        ),
        sources=(NIST_SHARES,),
        related=(
            "mechanical/Y-9303",
            "mechanical/Y-9305",
            "mechanical/Y-9301",
        ),
        formula=_formula,
    )
)
