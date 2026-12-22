"""mechanical/M-1011 — dimension chain by the statistical (root-sum-square) method, with the reject rate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._chain import CHAIN, LINKS, MAX_ALLOWED, MIN_ALLOWED, read_chain

CALC_ID = "mechanical/M-1011"

VARIANCE = Source(
    title="Variance of a linear combination of independent variables; normal distribution",
    license_status="public_domain",
    note="σ_0² = Σ c_i²·σ_i² for independent dimensions. With each tolerance equal to ±3σ_i this is the "
    "root-sum-square rule T_0 = √(Σ c_i²·T_i²). Shares outside given limits follow from the normal distribution.",
)


def tail(z: float) -> float:
    """Share of a normal distribution beyond z standard deviations on one side."""
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def _formula(v, ctx):
    chain = read_chain(CALC_ID, v)
    nominal = sum(row["coefficient"] * row["nominal"] for row in v["links"])
    middle = sum(c * m for c, m, _t in chain)
    squares = [(c * t) ** 2 for c, _m, t in chain]
    rss = math.sqrt(sum(squares))
    tolerance = v["correction_factor"] * rss
    arithmetic = sum(abs(c) * t for c, _m, t in chain)
    sigma = tolerance / 6.0
    out = {
        "closing_tolerance": tolerance,
        "closing_mean": middle,
        "closing_max": middle + 0.5 * tolerance,
        "closing_min": middle - 0.5 * tolerance,
        "closing_nominal": nominal,
        "standard_deviation": sigma,
        "worst_case_tolerance": arithmetic,
        "largest_share": max(squares) / sum(squares),
    }
    low, high = v["min_allowed"], v["max_allowed"]
    if low is not None or high is not None:
        below = tail((middle - low) / sigma) if low is not None else 0.0
        above = tail((high - middle) / sigma) if high is not None else 0.0
        out["reject_rate"] = (below + above) * 100.0
    if tolerance > arithmetic:
        ctx.warn(
            "above_worst_case",
            f"With the correction factor {v['correction_factor']:g} the statistical tolerance ({tolerance:.4g} mm) "
            f"is larger than the worst case ({arithmetic:.4g} mm), which cannot be exceeded; use the worst case.",
        )
    if out["largest_share"] > 0.5:
        ctx.warn(
            "one_dominant_link",
            f"One dimension contributes {out['largest_share'] * 100:.0f} % of the variance. The closing dimension "
            "then follows the distribution of that dimension, and the normal distribution assumed here is only as "
            "good as it is for that part.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tolerance stack-up of a dimension chain, statistical (RSS)",
        version="1.0.0",
        summary=(
            "Tolerance, mean and limits of the closing dimension of a chain of toleranced dimensions by the "
            "root-sum-square method, T_0 = C·√(Σ c_i²·T_i²), next to the worst-case tolerance. With limits for "
            "the closing dimension it also gives the expected share of assemblies outside them."
        ),
        keywords=(
            "RSS tolerance",
            "root sum square",
            "statistical tolerancing",
            "tolerance stack-up",
            "tolerance analysis",
            "dimension chain",
            "reject rate",
            "尺寸链",
            "统计公差",
            "概率法",
            "大数互换法",
            "均方根法",
            "封闭环公差",
            "公差叠加",
            "公差分析",
            "不合格率",
        ),
        inputs=(
            LINKS,
            Param(
                "correction_factor",
                "Factor on the root-sum-square tolerance for parts that are not normally distributed or not "
                "centred. 1 is the plain RSS; larger values are more cautious.",
                symbol="C",
                default=1.0,
                default_reason="plain root-sum-square: every dimension normal, centred, tolerance = ±3σ",
                hard_min=1.0,
                hard_max=3.0,
                range_reason="below 1 the parts would have to be better than their tolerance asks",
            ),
            MIN_ALLOWED,
            MAX_ALLOWED,
        ),
        outputs=(
            Output("closing_tolerance", "Statistical tolerance of the closing dimension (±3σ width).", "mm", "T_0"),
            Output("closing_mean", "Mean closing dimension (all parts at mid-tolerance).", "mm", "X_m"),
            Output("closing_max", "Mean plus half the statistical tolerance.", "mm", "X_max"),
            Output("closing_min", "Mean minus half the statistical tolerance.", "mm", "X_min"),
            Output("closing_nominal", "Closing dimension at the nominal sizes.", "mm", "X_0"),
            Output("standard_deviation", "Standard deviation of the closing dimension.", "mm", "σ_0"),
            Output("reject_rate", "Expected share of assemblies outside the allowed limits.", "percent", "p"),
            Output("worst_case_tolerance", "Worst-case tolerance, for comparison.", "mm", "T_wc"),
            Output("largest_share", "Largest single share in the variance.", "1", intermediate=True),
        ),
        formulas=(
            "X_m = Σ c_i·(x_i + (ES_i + EI_i)/2)",
            "T_i = ES_i − EI_i",
            "T_0 = C·√(Σ (c_i·T_i)²)",
            "σ_0 = T_0/6",
            "X_max, X_min = X_m ± T_0/2",
            "p = Φ((X_L − X_m)/σ_0) + Φ((X_m − X_U)/σ_0)",
            "T_wc = Σ |c_i|·T_i",
        ),
        assumptions=(
            "The dimensions are independent, each centred in its tolerance and normally distributed with the "
            "tolerance equal to six standard deviations.",
            "The closing dimension is normally distributed.",
        ),
        limitations=(
            "A process that runs off centre can give many more rejects than computed; check the process "
            "capability of the dimensions with the largest share.",
            "With C = 1 about 0.27 % of assemblies fall outside X_min to X_max.",
        ),
        sources=(CHAIN, VARIANCE),
        related=("mechanical/M-1010", "mechanical/M-1003"),
        formula=_formula,
    )
)
