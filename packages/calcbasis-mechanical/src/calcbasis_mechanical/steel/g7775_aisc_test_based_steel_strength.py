"""mechanical/G-7775 — strength of old steel from coupon tests, AISC 342-22 section A5."""

from __future__ import annotations

from math import erfc, exp, lgamma, log, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7775"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _cumulative(limit, freedom, shift):
    # P(T <= limit) for the noncentral t distribution: integrate over the ratio s of sample to true deviation
    spread = 1.0 / sqrt(2.0 * freedom)
    low, high, steps = max(0.0, 1.0 - 9.0 * spread), 1.0 + 9.0 * spread, 400
    size = (high - low) / steps
    front = log(2.0) + 0.5 * freedom * log(0.5 * freedom) - lgamma(0.5 * freedom)
    total = 0.0
    for i in range(steps + 1):
        s = low + i * size
        if s <= 0.0:
            continue
        density = exp(front + (freedom - 1.0) * log(s) - 0.5 * freedom * s * s)
        weight = 1.0 if i in (0, steps) else (4.0 if i % 2 else 2.0)
        total += weight * density * 0.5 * erfc((shift - limit * s) / sqrt(2.0))
    return total * size / 3.0


def _factor(count):
    root = sqrt(count)
    shift, low, high = 1.6448536269514722 * root, 1.0, 12.0
    for _ in range(44):
        middle = 0.5 * (low + high)
        if _cumulative(middle * root, count - 1.0, shift) < 0.90:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def _formula(v, ctx):
    count, mean, spread = v["samples"], v["mean_strength"], v["standard_deviation"]
    if spread >= mean:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the standard deviation is not below the mean. No result is returned.",
            hint="Check the two values.",
        )
    factor = _factor(count)
    lower = mean - factor * spread
    if lower <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the tests scatter too much for a lower-bound strength. No result is returned.",
            hint="Test more samples, or separate different steels.",
        )
    if count < 6:
        ctx.warn(
            "few_samples",
            "Use at least six samples, better eight or more. With fewer samples the factor becomes very large.",
        )
    return {
        "lower_bound_strength": lower,
        "expected_strength": mean,
        "tolerance_factor": factor,
        "variation": spread / mean,
        "lower_over_mean": lower / mean,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Strength of existing steel from coupon tests: lower-bound and expected values (AISC 342-22)",
        version="1.0.0",
        summary="Lower-bound yield or tensile strength of the steel in an existing building from tension tests, such that 95 % of the steel is stronger with 90 % confidence, and the expected strength.",
        keywords=(
            "AISC 342",
            "existing building seismic evaluation",
            "既有结构 抗震评估 AISC 342",
            "coupon test yield strength existing steel",
            "lower tolerance limit factor",
            "equivalent specified minimum yield stress",
            "90 % confidence 95 % exceedance",
            "tension test samples old steel",
            "既有钢材 取样试验 强度",
            "旧钢材 屈服强度 统计",
            "容许下限系数 k",
            "拉伸试验 样本 下限值",
        ),
        inputs=(
            Param(
                "samples",
                "Number of tension tests of the same steel.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=3.0,
                hard_max=200.0,
            ),
            Param(
                "mean_strength",
                "Mean of the measured yield stresses, or of the measured tensile strengths.",
                unit="MPa",
                symbol="F_avg",
                **_POS,
            ),
            Param(
                "standard_deviation",
                "Standard deviation of the sample, with n − 1 in the denominator.",
                unit="MPa",
                symbol="σ_t",
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "lower_bound_strength",
                "Lower-bound strength. It takes the place of the specified minimum value.",
                "MPa",
                "F_L",
            ),
            Output("expected_strength", "Expected strength, the mean of the tests.", "MPa", "F_e"),
            Output("tolerance_factor", "One-sided lower tolerance limit factor.", "1", "k"),
            Output("variation", "Coefficient of variation of the tests.", "1", "V", intermediate=True),
            Output("lower_over_mean", "Lower-bound strength over mean.", "1", "F_L/F_avg", intermediate=True),
        ),
        formulas=(
            "F_L = F_avg − k·σ_t",
            "F_e = F_avg",
            "P(T ≤ k·√n) = 0.90, T: noncentral t, n − 1 degrees of freedom, δ = 1.645·√n",
        ),
        assumptions=(
            "The test values follow a normal distribution.",
            "The samples come from one kind of steel. Shapes, plates and different building phases are separate groups.",
        ),
        limitations=(
            "AISC 342 works together with ASCE/SEI 41, which sets the seismic hazard, the analysis and the demands. These are inputs.",
            "How many samples to take and where is a rule of ASCE/SEI 41 and of section A5 of AISC 342.",
            "Coupons from webs and flanges can differ. Do not mix them without a correction.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 342-22, Seismic Provisions for Evaluation and Retrofit of Existing Structural Steel Buildings, August 1, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Commentary A5.3b, equation C-A5-1 and Table C-A5.2",
                note="Lower tolerance limit with 90 % confidence and 95 % above the limit; number of samples. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="The factor k is computed here from the noncentral t distribution. It agrees with the table of the commentary.",
            ),
        ),
        related=(
            "mechanical/G-7776",
            "mechanical/G-7780",
            "mechanical/G-8501",
        ),
        formula=_formula,
    )
)
