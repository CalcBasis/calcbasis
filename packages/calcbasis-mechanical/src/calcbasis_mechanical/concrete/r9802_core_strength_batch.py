"""mechanical/R-9802 — Strength of a batch of concrete from drilled cores (JGJ/T 384)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive
from ._sampling import tolerance_factor

CALC_ID = "mechanical/R-9802"
jgj384 = _read(
    "JGJ/T 384-2016, Technical specification for testing concrete strength with drilled core method",
    _MOHURD,
    2016,
    _LIBRARY + "92707b2500.html",
)


def _formula(v, ctx):
    count, mean, scatter = int(v["cores"]), v["mean_strength"], v["deviation"]
    small = v["core_size"] == "small"
    wanted = 20 if small else 15
    if count < wanted:
        ctx.warn("few_cores", f"A batch should have at least {wanted} cores of this size (6.3.1).")
    first = tolerance_factor(count, 0.05)
    second = tolerance_factor(count, 0.90 if small else 0.95)
    upper, lower = mean - first * scatter, mean - second * scatter
    if lower <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the scatter is too large for this mean value.",
            hint="Split the batch into parts that are alike.",
        )
    allowed = max(5.0, 0.10 * mean)
    if upper - lower > allowed * (1.0 + 1e-9):
        ctx.warn(
            "range_too_wide",
            "The two values are too far apart. Take more cores or split the batch. Otherwise do not give one strength for the batch.",
        )
    result = {
        "strength": upper,
        "lower_value": lower,
        "range": upper - lower,
        "allowed_range": allowed,
        "upper_factor": first,
        "lower_factor": second,
        "variation": 100.0 * scatter / mean,
    }
    if v["needed_strength"] is not None:
        result["utilization"] = 100.0 * v["needed_strength"] / upper
        if v["needed_strength"] > upper * (1.0 + 1e-9):
            ctx.warn("too_weak", "The batch is weaker than needed.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Strength of a batch of concrete from drilled cores (JGJ/T 384)",
        version="1.0.0",
        summary="Upper and lower value of the strength of a batch of concrete from the mean and the scatter of drilled cores, with the factors for the number of cores, and the value to use, to JGJ/T 384, 6.3.2.",
        keywords=(
            "drilled cores",
            "core test",
            "in-situ concrete strength",
            "existing structure",
            "tolerance factor",
            "sampling",
            "钻芯法",
            "芯样",
            "混凝土强度推定",
            "推定区间",
            "检测批",
            "现场检测",
            "JGJ/T 384",
        ),
        inputs=(
            Param(
                "core_size",
                "normal: cores of 100 mm. small: cores of a smaller diameter.",
                kind="choice",
                choices=("normal", "small"),
            ),
            Param(
                "cores",
                "Number of cores in the batch.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=10.0,
                hard_max=500.0,
            ),
            positive("mean_strength", "Mean strength of the cores.", "MPa", "f_m"),
            not_negative(
                "deviation", "Standard deviation of the strengths, with n − 1 in the denominator.", "MPa", "s_cu"
            ),
            positive("needed_strength", "Strength that the design needs, as a cube strength.", "MPa", "f_n", False),
        ),
        outputs=(
            Output("strength", "Upper value. The code advises this one as the strength of the batch.", "MPa", "f_e1"),
            Output("lower_value", "Lower value.", "MPa", "f_e2"),
            Output("range", "Upper less lower value.", "MPa", "Δ_f"),
            Output("allowed_range", "Largest distance of the two values.", "MPa", "Δ_a"),
            Output("upper_factor", "Factor of the upper value.", "1", "k_1"),
            Output("lower_factor", "Factor of the lower value.", "1", "k_2"),
            Output("variation", "Standard deviation over mean strength.", "percent", "v_c"),
            Output("utilization", "Needed strength over the strength of the batch.", "percent", "η"),
        ),
        formulas=(
            "f_e1 = f_m − k_1·s_cu, f_e2 = f_m − k_2·s_cu",
            "k_1: P(T ≤ k_1·√n) = 0.05; k_2: P(T ≤ k_2·√n) = 0.95, for small cores 0.90",
            "T follows the noncentral t distribution with n − 1 degrees of freedom and the shift 1.645·√n",
            "Δ_f = f_e1 − f_e2 ≤ Δ_a = max(5 MPa, 0.10·f_m)",
            "v_c = s_cu/f_m",
        ),
        assumptions=(
            "The strengths of the batch follow a normal distribution.",
            "The factors are calculated and not read from a table. For the numbers of cores we compared, they agree with Table A.0.2 of the standard to five decimals.",
        ),
        limitations=(
            "Follows JGJ/T 384-2016. No newer edition was found in December 2026; check before use.",
            "For a single member take the lowest of at least three cores, not this calculation (6.3.4).",
            "Cores that differ a lot may only be left out by the rules of GB/T 4883.",
            "The strengths must already be those of cores with equal height and diameter. The result is rounded to 0.1 MPa in a report.",
            "Values for a design with other codes, for example EN 13791, follow other rules.",
        ),
        sources=(
            jgj384("6.3.1 and 6.3.2", "Number of cores and strength of a batch."),
            jgj384("Appendix A", "Meaning of the factors."),
        ),
        related=(
            "mechanical/R-1303",
            "mechanical/R-1304",
            "mechanical/R-8601",
        ),
        formula=_formula,
    )
)
