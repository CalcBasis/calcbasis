"""mechanical/D-3206 — spread of a crystal size distribution."""

from __future__ import annotations

import math
from itertools import pairwise

from calcbasis import CalcError, Calculation, Output, register

from ._common import SIZE_SPREAD, positive

CALC_ID = "mechanical/D-3206"


def _formula(v, ctx):
    names = ("size_10", "size_16", "size_50", "size_84", "size_90")
    given = [v[n] for n in names if v[n] is not None]
    if any(b < a for a, b in pairwise(given)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the sizes must rise with the share that is finer.",
            hint="size_16 is the size below which 16 % of the mass lies.",
        )
    fine, middle, coarse = v["size_16"], v["size_50"], v["size_84"]
    log_spread = 0.5 * math.log(coarse / fine)
    if log_spread > 15.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the sizes lie too far apart.", hint="Check the units.")
    out = {
        "variation_coefficient": (coarse - fine) / (2.0 * middle),
        "geometric_deviation": math.exp(log_spread),
        "lognormal_variation": math.sqrt(math.expm1(log_spread**2)),
        "skewness_ratio": (coarse / middle) / (middle / fine),
    }
    if v["size_10"] is not None and v["size_90"] is not None:
        out["span"] = (v["size_90"] - v["size_10"]) / middle
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Coefficient of variation of a crystal size distribution",
        version="1.0.0",
        summary=(
            "How wide a size distribution is, from the sizes below which 16, 50 and 84 % of the mass lie: "
            "coefficient of variation, geometric standard deviation and span, with a sign whether it is lopsided."
        ),
        keywords=(
            "coefficient of variation",
            "crystal size distribution",
            "span of particle size",
            "geometric standard deviation",
            "d10 d50 d90",
            "变异系数",
            "粒度分布宽度",
            "跨度",
            "粒径分布",
            "几何标准偏差",
        ),
        inputs=(
            positive("size_16", "Size below which 16 % of the mass lies.", "um", "L_16"),
            positive("size_50", "Median size by mass.", "um", "L_50"),
            positive("size_84", "Size below which 84 % of the mass lies.", "um", "L_84"),
            positive("size_10", "Size below which 10 % of the mass lies, for the span.", "um", "L_10", required=False),
            positive("size_90", "Size below which 90 % of the mass lies, for the span.", "um", "L_90", required=False),
        ),
        outputs=(
            Output("variation_coefficient", "Coefficient of variation from the two sizes.", "1", "C_v"),
            Output("geometric_deviation", "Geometric standard deviation.", "1", "σ_g"),
            Output(
                "lognormal_variation",
                "Coefficient of variation of a lognormal distribution with this geometric deviation.",
                "1",
                "C_g",
            ),
            Output(
                "skewness_ratio",
                "Spread of the coarse half over that of the fine half on a log scale of sizes: 1 for a lognormal distribution.",
                "1",
                "R_s",
            ),
            Output("span", "Span.", "1", "S_p"),
        ),
        formulas=(
            "C_v = (L_84 − L_16)/(2·L_50)",
            "σ_g = (L_84/L_16)^0.5",
            "C_g = [exp(ln²σ_g) − 1]^0.5",
            "R_s = L_84·L_16/L_50²",
            "S_p = (L_90 − L_10)/L_50",
        ),
        assumptions=(("16 and 84 % lie one standard deviation from the middle of a normal distribution."),),
        limitations=(
            (
                "Two distributions with the same coefficient can differ in their fines. Look at the whole curve "
                "when filtering is slow."
            ),
            ("Sieves, laser instruments and microscopes measure different sizes: compare only like with like."),
        ),
        sources=(SIZE_SPREAD,),
        related=(
            "mechanical/D-3201",
            "mechanical/D-3209",
        ),
        formula=_formula,
    )
)
