"""mechanical/R-1304 — Acceptance of concrete strength with fewer than 10 results (GB/T 50107)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._mix import CUBE, SCOPE_ACCEPT, gb50107

CALC_ID = "mechanical/R-1304"


def _formula(v, ctx):
    grade, count = v["cube_strength"], v["count"]
    if count >= 10:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: 10 results or more need the statistical method.", hint="Use mechanical/R-1303."
        )
    mean, least = v["mean_strength"], v["least_strength"]
    if least > mean:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: least_strength must not be above mean_strength.",
            hint="Both come from the same batch.",
        )
    factor = 1.15 if grade < 60.0 else 1.10
    use = (100.0 * factor * grade / mean, 100.0 * 0.95 * grade / least)
    if use[0] > 100.0 * (1.0 + 1e-9):
        ctx.warn("mean_too_low", "The mean strength is too low. The batch does not meet the grade.")
    if use[1] > 100.0 * (1.0 + 1e-9):
        ctx.warn("lowest_too_low", "The lowest result is too low. The batch does not meet the grade.")
    return {
        "utilization": max(use),
        "needed_mean": factor * grade,
        "needed_least": 0.95 * grade,
        "mean_utilization": use[0],
        "least_utilization": use[1],
        "mean_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Acceptance of concrete strength with fewer than 10 results (GB/T 50107)",
        version="1.0.0",
        summary="Checks whether a small batch of fewer than 10 cube results meets the strength grade by the non-statistical method, to GB/T 50107.",
        keywords=(
            "concrete strength evaluation",
            "cube test",
            "acceptance",
            "small batch",
            "conformity",
            "GB/T 50107",
            "混凝土强度评定",
            "非统计方法",
            "试块",
            "检验批",
            "少于10组",
        ),
        inputs=(
            CUBE,
            Param(
                "count",
                "Number of results in the batch. One result is the value of one group of three cubes.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=1,
            ),
            positive("mean_strength", "Mean of the results.", "MPa", "m_f"),
            positive("least_strength", "Lowest result.", "MPa", "f_min"),
        ),
        outputs=(
            Output("utilization", "Larger of the two checks. The batch passes up to 100 %.", "percent", "η"),
            Output("needed_mean", "Mean strength that is needed.", "MPa", "m_n"),
            Output("needed_least", "Lowest result that is allowed.", "MPa", "f_n"),
            Output("mean_utilization", "Check of the mean.", "percent", "η_m"),
            Output("least_utilization", "Check of the lowest result.", "percent", "η_f"),
            Output("mean_factor", "Factor for the mean.", "1", "λ_3"),
        ),
        formulas=(
            "m_n = λ_3·f_cuk, λ_3 = 1.15 below C60 and 1.10 from C60",
            "f_n = 0.95·f_cuk",
            "η = max(m_n/m_f, f_n/f_min)",
        ),
        assumptions=("All results belong to one grade, one age and nearly the same mix and production.",),
        limitations=(
            SCOPE_ACCEPT,
            "One single result must reach the full mean factor.",
            "Results of 100 mm or 200 mm cubes must be changed to 150 mm cubes first (4.3.2).",
            "A batch that fails may still be judged by cores or other tests on the structure.",
        ),
        sources=(gb50107("5.2.1, 5.2.2", "Method without statistics and its factors."),),
        related=(
            "mechanical/R-1303",
            "mechanical/R-1301",
        ),
        formula=_formula,
    )
)
