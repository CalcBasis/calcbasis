"""mechanical/N-3306 — judging the counts of a clean room test."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50073_EVALUATION

CALC_ID = "mechanical/N-3306"


def _t_density(t, nu):
    log = (
        math.lgamma((nu + 1.0) / 2.0)
        - math.lgamma(nu / 2.0)
        - 0.5 * math.log(nu * math.pi)
        - (nu + 1.0) / 2.0 * math.log1p(t * t / nu)
    )
    return math.exp(log)


def _t_tail(t, nu, steps=2000):
    width = t / steps
    total = _t_density(0.0, nu) + _t_density(t, nu)
    for i in range(1, steps):
        total += _t_density(i * width, nu) * (4.0 if i % 2 else 2.0)
    return 0.5 - total * width / 3.0


def _t_quantile(nu, tail=0.05):
    low, high = 0.0, 400.0
    for _ in range(200):
        middle = 0.5 * (low + high)
        if _t_tail(middle, nu) > tail:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def _formula(v, ctx):
    values = [row["value"] for row in v["counts"]]
    count = len(values)
    mean = sum(values) / count
    out = {"point_count": float(count), "mean": mean}
    if count > 1:
        variance = sum((x - mean) ** 2 for x in values) / (count - 1)
        deviation = math.sqrt(variance)
        error = deviation / math.sqrt(count)
        out["standard_deviation"] = deviation
        out["standard_error"] = error
        if count <= 10:
            t_value = _t_quantile(float(count - 1))
            out["t_value"] = t_value
            out["upper_confidence_limit"] = mean + t_value * error
    elif count == 1:
        ctx.warn(
            "single_point",
            "One point alone gives no standard deviation, so only the mean is reported. Clause A.3.5 wants a "
            "room with one point sampled at least three times.",
        )
    if count <= 10 and "upper_confidence_limit" in out:
        governing = out["upper_confidence_limit"]
    else:
        governing = mean
        if count > 10:
            ctx.warn(
                "mean_only",
                "The test used more than ten points, so clause A.5.2 judges the mean itself and no confidence "
                "limit is needed.",
            )
    out["governing_value"] = governing
    limit = v["class_limit"]
    if limit is not None:
        out["meets"] = 1.0 if governing <= limit else 0.0
        if governing > limit:
            ctx.warn(
                "above_class",
                "The value that is judged lies above the limit of the class, so the room does not keep inside it.",
            )
        if max(values) > limit:
            ctx.warn(
                "point_above_class",
                "One of the points alone lies above the limit of the class, which clause A.5 does not allow either.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Judging the particle counts of a clean room test with the upper confidence limit of the mean (GB "
            "50073 clause A.5)"
        ),
        version="1.0.0",
        summary=(
            "Judging the particle counts of a clean room test, after clause A.5 of GB 50073: with ten sampling "
            "points or fewer the mean alone is not enough, so the standard deviation, the standard error and the "
            "upper 95 % confidence limit of the mean are worked out and that limit has to stay inside the class, "
            "while with more than ten points the mean itself is what is judged."
        ),
        keywords=(
            "clean room evaluation",
            "upper confidence limit",
            "standard error of the mean",
            "particle count statistics",
            "cleanliness class check",
            "洁净度评定",
            "95 % 置信上限",
            "标准误差",
            "平均值",
            "洁净室验收",
        ),
        inputs=(
            Param(
                "counts",
                "Mean count of each sampling point, as particles in each m³. Give one row for each point.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param("value", "Mean count of that point.", unit="1/m**3", symbol="x", hard_min=0.0, hard_max=1e12),
                ),
            ),
            Param(
                "class_limit",
                "Limit of the class of the room for that particle size, to judge the result against. Leave it out to get the statistics alone.",
                unit="1/m**3",
                symbol="C_nm",
                hard_min=0.0,
                hard_max=1e12,
                required=False,
            ),
        ),
        outputs=(
            Output("point_count", "Sampling points the test used.", "1", "n"),
            Output("mean", "Mean of the counts of all the points.", "1/m**3", "x_m"),
            Output("standard_deviation", "Standard deviation of those means.", "1/m**3", "s"),
            Output("standard_error", "Standard error of the mean.", "1/m**3", "s_e"),
            Output(
                "t_value", "Value of the t distribution for 95 % on one side with n − 1 degrees of freedom.", "1", "t"
            ),
            Output("upper_confidence_limit", "Upper 95 % confidence limit of the mean.", "1/m**3", "U"),
            Output(
                "governing_value",
                (
                    "Value that is judged against the class: the confidence limit with ten points or fewer, the mean "
                    "above that."
                ),
                "1/m**3",
                "x_g",
            ),
            Output("meets", "1 when the room keeps inside its class, 0 when it does not.", "1", "m"),
        ),
        formulas=(
            "x_m = Σx_i/n",
            "s = √(Σ(x_i − x_m)²/(n − 1))",
            "s_e = s/√n",
            "U = x_m + t·s_e",
        ),
        assumptions=(
            (
                "The counts of the points are a sample of the whole room, which is what the confidence limit of the "
                "clause stands for."
            ),
            "The counts are taken as normally spread around the mean, which is what the t distribution asks for.",
            "Each point is weighted the same, which is what the clause does.",
        ),
        limitations=(
            (
                "Clause A.5.2 asks for the confidence limit only where the room has ten sampling points or fewer. "
                "Above that the mean is judged on its own, which this follows."
            ),
            (
                "The count of every single point also has to stay inside the class, which the clause asks for apart "
                "from the mean. That check is not made here."
            ),
            (
                "The standard prints the t values as a table, which was not read. They are worked out here from the t "
                "distribution itself, which gives 6.31 for one degree of freedom, 2.92 for two and 1.83 for nine."
            ),
            (
                "Where a point was sampled several times, the mean of that point goes in as one row, which is what "
                "clause A.5.1 asks for."
            ),
        ),
        sources=(GB_50073_EVALUATION,),
        related=(
            "mechanical/N-3305",
            "mechanical/N-3308",
            "mechanical/N-3304",
            "mechanical/N-3301",
        ),
        formula=_formula,
    )
)
