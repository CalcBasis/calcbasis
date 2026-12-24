"""mechanical/R-1303 — Acceptance of concrete strength by statistics, known or unknown scatter (GB/T 50107)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._mix import CUBE, SCOPE_ACCEPT, gb50107

CALC_ID = "mechanical/R-1303"


def _formula(v, ctx):
    grade, count = v["cube_strength"], v["count"]
    mean, least = v["mean_strength"], v["least_strength"]
    if least > mean:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: least_strength must not be above mean_strength.",
            hint="Both come from the same batch.",
        )
    scatter = max(v["scatter"], 2.5)
    if v["method"] == "known_scatter":
        if count != 3:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: this method takes exactly 3 results in a row.",
                hint="Use unknown_scatter for 10 results or more.",
            )
        need_mean = grade + 0.7 * scatter
        need_least = max(grade - 0.7 * scatter, (0.85 if grade <= 20.0 else 0.90) * grade)
    else:
        if count < 10:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: fewer than 10 results need the other method.",
                hint="Use mechanical/R-1304.",
            )
        first, second = (1.15, 0.90) if count < 15 else ((1.05, 0.85) if count < 20 else (0.95, 0.85))
        need_mean = grade + first * scatter
        need_least = second * grade
    use = (100.0 * need_mean / mean, 100.0 * need_least / least)
    if use[0] > 100.0 * (1.0 + 1e-9):
        ctx.warn("mean_too_low", "The mean strength is too low. The batch does not meet the grade.")
    if use[1] > 100.0 * (1.0 + 1e-9):
        ctx.warn("lowest_too_low", "The lowest result is too low. The batch does not meet the grade.")
    return {
        "utilization": max(use),
        "needed_mean": need_mean,
        "needed_least": need_least,
        "mean_utilization": use[0],
        "least_utilization": use[1],
        "scatter_used": scatter,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Acceptance of concrete strength by statistics, known or unknown scatter (GB/T 50107)",
        version="1.0.0",
        summary="Checks whether a batch of cube results meets the strength grade by the statistical methods, with a known standard deviation (3 results) or an unknown one (10 results or more), to GB/T 50107.",
        keywords=(
            "concrete strength evaluation",
            "cube test",
            "acceptance",
            "conformity",
            "standard deviation",
            "GB/T 50107",
            "混凝土强度评定",
            "检验批",
            "统计方法",
            "标准差已知",
            "标准差未知",
            "试块",
        ),
        inputs=(
            CUBE,
            Param(
                "method",
                "known_scatter: steady production, σ from the last period. unknown_scatter: σ from this batch.",
                kind="choice",
                choices=("known_scatter", "unknown_scatter"),
                default="unknown_scatter",
                default_reason="usual on a building site",
            ),
            Param(
                "count",
                "Number of results in the batch. One result is the value of one group of three cubes.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=3,
            ),
            positive("mean_strength", "Mean of the results.", "MPa", "m_f"),
            positive("least_strength", "Lowest result.", "MPa", "f_min"),
            not_negative(
                "scatter",
                "Standard deviation of the results: of the last period for known_scatter, of this batch for unknown_scatter.",
                "MPa",
                "S_f",
            ),
        ),
        outputs=(
            Output("utilization", "Larger of the two checks. The batch passes up to 100 %.", "percent", "η"),
            Output("needed_mean", "Mean strength that is needed.", "MPa", "m_n"),
            Output("needed_least", "Lowest result that is allowed.", "MPa", "f_n"),
            Output("mean_utilization", "Check of the mean.", "percent", "η_m"),
            Output("least_utilization", "Check of the lowest result.", "percent", "η_f"),
            Output("scatter_used", "Standard deviation that counts.", "MPa", "σ"),
        ),
        formulas=(
            "Known: m_n = f_cuk + 0.7·σ",
            "Known: f_n = max(f_cuk − 0.7·σ, k·f_cuk), k = 0.85 up to C20 and 0.90 above",
            "Unknown: m_n = f_cuk + λ_1·σ, f_n = λ_2·f_cuk",
            "λ_1 = 1.15, 1.05, 0.95 and λ_2 = 0.90, 0.85, 0.85 for 10 to 14, 15 to 19 and 20 or more results",
            "σ = max(S_f, 2.5 MPa)",
            "η = max(m_n/m_f, f_n/f_min)",
        ),
        assumptions=("All results belong to one grade, one age and nearly the same mix and production.",),
        limitations=(
            SCOPE_ACCEPT,
            "For known_scatter the last period lasts 60 to 90 days and has at least 45 results.",
            "Results of 100 mm or 200 mm cubes must be changed to 150 mm cubes first (4.3.2).",
            "A batch that fails may still be judged by cores or other tests on the structure.",
        ),
        sources=(gb50107("5.1.2, 5.1.3", "Two statistical methods, factors and least standard deviation."),),
        related=(
            "mechanical/R-1304",
            "mechanical/R-1301",
        ),
        formula=_formula,
    )
)
