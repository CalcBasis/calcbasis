"""mechanical/Y-9303 — control limits of c and u charts."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NIST_COUNTS

CALC_ID = "mechanical/Y-9303"


def _formula(v, ctx):
    mean, k, n = v["defects"] / v["samples"], v["limit_width"], v["units"]
    high, low = mean + k * math.sqrt(mean), max(0.0, mean - k * math.sqrt(mean))
    root = math.sqrt(mean + 0.375)
    if mean < 5.0:
        ctx.warn(
            "few_defects", "Less than 5 defects per sample on average: take larger samples or use the root limits."
        )
    out = {
        "centre": mean,
        "upper_count": high,
        "lower_count": low,
        "centre_unit": mean / n,
        "upper_unit": high / n,
        "lower_unit": low / n,
        "root_upper": (root + 0.5 * k) ** 2 - 0.375,
        "root_lower": max(0.0, max(0.0, root - 0.5 * k) ** 2 - 0.375),
    }
    if v["found"] is not None:
        inside = low <= v["found"] <= high
        out["signal"] = 0 if inside else 1
        if not inside:
            ctx.warn("out_of_control", "The new sample is outside a control limit: look for a cause.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Control limits of c and u charts",
        version="1.0.0",
        summary="Limits for the number of defects per inspected unit and per unit of area or length, with the limits by the square-root transformation.",
        keywords=(
            "c chart",
            "u chart",
            "defects per unit",
            "Poisson",
            "control limits",
            "缺陷数",
            "c控制图",
            "u控制图",
            "单位缺陷数",
        ),
        inputs=(
            Param(
                "defects",
                "Defects counted in all earlier samples.",
                symbol="ΣC",
                hard_min=0.0,
                hard_min_exclusive=True,
                whole=True,
            ),
            Param("samples", "Number of these samples.", symbol="m", hard_min=1.0, whole=True),
            Param(
                "units",
                "Inspected units per sample, such as pieces, m² or m of weld.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one unit per sample",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("found", "Defects in a new sample to check.", symbol="C_i", required=False, hard_min=0.0, whole=True),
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
            Output("centre", "Mean number of defects per sample.", "1", "c_m"),
            Output("upper_count", "Upper limit of the number per sample.", "1", "U_c"),
            Output("lower_count", "Lower limit; 0 means that there is none.", "1", "L_c"),
            Output("centre_unit", "Mean number per unit.", "1", "u_m"),
            Output("upper_unit", "Upper limit per unit.", "1", "U_u"),
            Output("lower_unit", "Lower limit per unit.", "1", "L_u"),
            Output("root_upper", "Upper limit of the number by Anscombe's transformation.", "1", "U_A"),
            Output("root_lower", "Lower limit of the number by Anscombe's transformation.", "1", "L_A"),
            Output("signal", "1 when the new sample is outside U_c or L_c, else 0.", "1", "k_s"),
        ),
        formulas=(
            "c_m = ΣC/m, U_c, L_c = c_m ± k·√c_m",
            "u_m = c_m/n, U_u = U_c/n",
            "U_A, L_A = (√(c_m + 3/8) ± k/2)² − 3/8",
        ),
        assumptions=(
            "Defects are independent and rare against the places where they could be (Poisson).",
            "All samples have the same size.",
        ),
        limitations=(
            "Defects that come in clusters spread more than Poisson and give false signals.",
            "Below a mean of 9 there is no lower three-sigma limit.",
        ),
        sources=(NIST_COUNTS,),
        related=(
            "mechanical/Y-9302",
            "mechanical/Y-9301",
        ),
        formula=_formula,
    )
)
