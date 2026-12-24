"""mechanical/R-9803 — Interval for the mean and the 5 % value of a batch tested on site (GB/T 50784)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive
from ._sampling import tolerance_factor

CALC_ID = "mechanical/R-9803"
gb50784 = _read(
    "GB/T 50784-2013, Technical standard for in-situ inspection of concrete structure",
    _MOHURD,
    2013,
    _LIBRARY + "539cf5e765.html",
)


def _formula(v, ctx):
    count, mean, scatter = int(v["samples"]), v["mean_strength"], v["deviation"]
    miss = 0.05 if v["confidence"] == "0.90" else 0.10
    near, far = tolerance_factor(count, 0.05), tolerance_factor(count, 1.0 - miss)
    up, down = tolerance_factor(count, 0.95, 0.0), tolerance_factor(count, 1.0 - miss, 0.0)
    high, low = mean - near * scatter, mean - far * scatter
    if low <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the scatter is too large for this mean value.",
            hint="Split the batch into parts that are alike, or test more samples.",
        )
    middle = (high + low) / 2.0
    allowed = max(5.0, 0.1 * middle)
    if high - low > allowed * (1.0 + 1e-9):
        ctx.warn(
            "range_too_wide",
            "The two values are too far apart for one strength of the batch. Test more samples or split the batch (4.2.12).",
        )
    result = {
        "upper_value": high,
        "lower_value": low,
        "range": high - low,
        "allowed_range": allowed,
        "mean_upper": mean + up * scatter,
        "mean_lower": mean - down * scatter,
        "upper_factor": near,
        "lower_factor": far,
        "mean_factor": up,
    }
    if v["needed_strength"] is not None:
        result["utilization"] = 100.0 * v["needed_strength"] / high
        if v["needed_strength"] > high * (1.0 + 1e-9):
            ctx.warn("too_weak", "Even the upper value is below the needed strength.")
        elif v["needed_strength"] > low * (1.0 + 1e-9):
            ctx.warn(
                "between",
                "The needed strength lies between the two values. The batch passes only with a value near the upper one.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Interval for the mean and the 5 % value of a batch tested on site (GB/T 50784)",
        version="1.0.0",
        summary="Upper and lower limits of the mean and of the value that 95 % of a batch reaches, from the mean and the scatter of the samples, to GB/T 50784, 3.4.7.",
        keywords=(
            "site inspection",
            "sampling inspection",
            "confidence interval",
            "characteristic value",
            "tolerance factor",
            "existing structure",
            "现场检测",
            "推定区间",
            "计量抽样",
            "检验批",
            "特征值",
            "置信度",
            "GB/T 50784",
        ),
        inputs=(
            Param(
                "samples",
                "Number of samples in the batch.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=5.0,
                hard_max=500.0,
            ),
            positive("mean_strength", "Mean of the results.", "MPa", "m_x"),
            not_negative(
                "deviation", "Standard deviation of the results, with n − 1 in the denominator.", "MPa", "s_x"
            ),
            Param(
                "confidence",
                "0.90: the usual case. 0.85: allowed in special cases, with a probability of 0.10 of passing a bad batch.",
                kind="choice",
                choices=("0.90", "0.85"),
                default="0.90",
                default_reason="the usual case (3.4.7)",
            ),
            positive("needed_strength", "Strength that the batch must reach.", "MPa", "f_n", False),
        ),
        outputs=(
            Output("upper_value", "Upper value of the strength that 95 % of the batch reaches.", "MPa", "x_u"),
            Output("lower_value", "Lower value of it.", "MPa", "x_l"),
            Output("range", "Upper less lower value.", "MPa", "Δ_x"),
            Output(
                "allowed_range", "Largest distance of the two for the compressive strength of concrete.", "MPa", "Δ_a"
            ),
            Output("mean_upper", "Upper value of the mean of the batch.", "MPa", "μ_u"),
            Output("mean_lower", "Lower value of the mean of the batch.", "MPa", "μ_l"),
            Output("upper_factor", "Factor of the upper value.", "1", "k_u"),
            Output("lower_factor", "Factor of the lower value.", "1", "k_l"),
            Output("mean_factor", "Factor of the upper value of the mean.", "1", "k_m"),
            Output("utilization", "Needed strength over the upper value.", "percent", "η"),
        ),
        formulas=(
            "x_u = m_x − k_u·s_x, x_l = m_x − k_l·s_x",
            "P(T ≤ k_u·√n) = 0.05, P(T ≤ k_l·√n) = 0.95, or 0.90 for the confidence 0.85",
            "T: noncentral t distribution with n − 1 degrees of freedom and the shift 1.645·√n",
            "μ_u = m_x + k_m·s_x, k_m = t_0.95/√n with n − 1 degrees of freedom",
            "μ_l = m_x − k_m·s_x, with t_0.90 for the confidence 0.85",
            "Δ_x = x_u − x_l ≤ Δ_a = max[5 MPa, 0.05·(x_u + x_l)]",
        ),
        assumptions=(
            "The results follow a normal distribution, and its scatter is known only from the samples.",
            "The factors are calculated and not read from a table. For the numbers of samples we compared, they agree with the table of the standard.",
        ),
        limitations=(
            "Follows GB/T 50784-2013. No newer edition was found in December 2026; check before use.",
            "The largest distance of the two values is the rule for the compressive strength of concrete (4.2.12). For splitting strength it is 0.1 times the mean of the two (4.3.7).",
            "For cores to JGJ/T 384 use mechanical/R-9802.",
            "The batch must be of one kind: the same grade, age, curing and kind of member.",
        ),
        sources=(
            gb50784("3.4.7", "Limits of the mean and of the 5 % value."),
            gb50784("4.2.11 and 4.2.12", "Distance of the two values."),
        ),
        related=(
            "mechanical/R-9802",
            "mechanical/R-1303",
        ),
        formula=_formula,
    )
)
