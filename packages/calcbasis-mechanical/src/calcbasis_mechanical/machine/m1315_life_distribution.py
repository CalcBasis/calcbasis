"""mechanical/M-1315 — life distribution from test results: Weibull and lognormal."""

from __future__ import annotations

import math
from statistics import NormalDist

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._strength import bisect, optional

CALC_ID = "mechanical/M-1315"
LIKELIHOOD = Source(
    title="Maximum likelihood fit of a life distribution with tests stopped early",
    license_status="own_derivation",
    note="A failed part adds the density at its life to the likelihood, a part that was stopped early adds the survival "
    "probability. For the Weibull distribution the derivative by the scale gives η^β = Σt^β/r and leaves one equation for β. For "
    "the lognormal distribution mean and deviation of the logarithms are used, the deviation with n − 1.",
)


def _formula(v, ctx):
    lives = []
    for row in v["tests"]:
        for name, bad in (("failed_count", True), ("stopped_count", False)):
            if row[name] != int(row[name]):
                raise CalcError(
                    "invalid_value", f"{CALC_ID}: {name} is not a whole number.", hint="Give the number of parts."
                )
            if row[name] > 0.0:
                lives.append((row["life"], row[name], bad))
    failed = sum(n for _, n, bad in lives if bad)
    distinct = {t for t, _, bad in lives if bad}
    if failed < 2 or len(distinct) < 2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at least two failures with different lives are needed.",
            hint="Test more parts, or run the stopped ones on until they fail.",
        )
    total = sum(n for _, n, _ in lives)
    share = v["reliability"] / 100.0
    target = v["target_life"]
    out = {"failures": failed, "sample_size": total}
    if v["distribution"] == "weibull":
        top = max(t for t, _, _ in lives)
        x = [(math.log(t / top), n, bad) for t, n, bad in lives]
        mean_log = sum(n * a for a, n, bad in x if bad) / failed

        def slope(beta: float) -> float:
            weight = [n * math.exp(beta * a) for a, n, _ in x]
            return sum(w * a for w, (a, _, _) in zip(weight, x, strict=True)) / sum(weight) - 1.0 / beta - mean_log

        high = 1.0
        while slope(high) < 0.0:
            high *= 2.0
        beta = bisect(slope, 1e-6, high)
        scale = top * (sum(n * math.exp(beta * a) for a, n, _ in x) / failed) ** (1.0 / beta)

        def life(survival: float) -> float:
            return scale * (-math.log(survival)) ** (1.0 / beta)

        out |= {"shape": beta, "scale": scale, "mean_life": scale * math.gamma(1.0 + 1.0 / beta)}
        if target is not None:
            out["target_reliability"] = 100.0 * math.exp(-((target / scale) ** beta))
        if beta < 1.0:
            ctx.warn(
                "early_failures",
                "The shape is below 1: the failure rate falls with time, which points to faults from production.",
            )
    else:
        if failed != total:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the lognormal fit needs a failure of every part.",
                hint="Use distribution = weibull for tests that were stopped early.",
            )
        mu = sum(n * math.log(t) for t, n, _ in lives) / total
        spread = math.sqrt(sum(n * (math.log(t) - mu) ** 2 for t, n, _ in lives) / (total - 1.0))
        normal = NormalDist()

        def life(survival: float) -> float:
            return math.exp(mu - spread * normal.inv_cdf(survival))

        out |= {"log_deviation": spread, "mean_life": math.exp(mu + spread**2 / 2.0)}
        if target is not None:
            out["target_reliability"] = 100.0 * normal.cdf((mu - math.log(target)) / spread)
    out |= {"reliable_life": life(share), "median_life": life(0.5), "scatter_ratio": life(0.1) / life(0.9)}
    if failed < 6:
        ctx.warn("few_failures", "With fewer than six failures the result is only a rough guide.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Life distribution from test results",
        version="1.0.0",
        summary="Weibull or lognormal distribution fitted to the lives of tested parts, with parts that did not fail, and the life for "
        "a wanted reliability.",
        keywords=(
            "weibull",
            "life distribution",
            "B10 life",
            "lognormal life",
            "reliability test",
            "censored data",
            "suspended tests",
            "威布尔分布",
            "寿命分布",
            "存活率",
            "B10 寿命",
        ),
        inputs=(
            Param(
                "tests",
                "Tested parts, one row each. Use one unit for all lives: cycles, hours or kilometres.",
                kind="table",
                min_rows=2,
                max_rows=200,
                fields=(
                    Param("life", "Life of the part.", symbol="t_i", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "failed_count",
                        "Number of parts that failed at this life.",
                        symbol="f_i",
                        default=1.0,
                        default_reason="one failed part",
                        hard_min=0.0,
                    ),
                    Param(
                        "stopped_count",
                        "Number of parts that were still good when the test was stopped at this life.",
                        symbol="g_i",
                        default=0.0,
                        default_reason="none",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "distribution",
                "Kind of distribution.",
                kind="choice",
                choices=("weibull", "lognormal"),
                default="weibull",
                default_reason="usual for bearings, gears and springs",
            ),
            Param(
                "reliability",
                "Share of parts that has to reach the reliable life.",
                unit="percent",
                symbol="R",
                default=90.0,
                default_reason="gives the B10 life",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=99.9999,
            ),
            optional("target_life", "Life for which the reliability is wanted.", None, "t_z"),
        ),
        outputs=(
            Output("reliable_life", "Life that the wanted share of parts reaches.", "1", "t_R"),
            Output("target_reliability", "Share of parts that reaches the target life.", "percent", "R_z"),
            Output("shape", "Shape of the Weibull distribution.", "1", "β"),
            Output("scale", "Life by which 63.2 % have failed.", "1", "η"),
            Output("log_deviation", "Standard deviation of the natural logarithms of life.", "1", "s"),
            Output("median_life", "Life that half of the parts reach.", "1", "t_50"),
            Output("mean_life", "Mean life.", "1", "t_m"),
            Output("scatter_ratio", "Life reached by 10 % over life reached by 90 %.", "1", "T_N"),
            Output("failures", "Number of failed parts.", "1", "r"),
            Output("sample_size", "Number of tested parts.", "1", "n"),
        ),
        formulas=(
            "n_i = f_i + g_i, r = Σf_i, n = Σn_i",
            "weibull: R(t) = exp(−(t/η)^β)",
            "Σn_i·t_i^β·ln t_i/Σn_i·t_i^β − 1/β = Σf_i·ln t_i/r",
            "η = (Σn_i·t_i^β/r)^(1/β)",
            "t_R = η·(−ln R)^(1/β), t_m = η·Γ(1 + 1/β)",
            "lognormal: μ = Σf_i·ln t_i/n, s = √(Σf_i·(ln t_i − μ)²/(n − 1))",
            "t_R = exp(μ − s·Φ⁻¹(R)), t_m = exp(μ + s²/2)",
            "T_N = t_10/t_90",
        ),
        assumptions=(
            "All parts were tested in the same way and fail for the same reason.",
            "Life starts at zero; there is no time without failures.",
        ),
        limitations=(
            "This is the best estimate, without a confidence range; small samples give a shape that is too high.",
            "A reliability far above what the sample size can show is an extrapolation.",
        ),
        sources=(LIKELIHOOD,),
        related=("mechanical/M-3108", "mechanical/M-1115", "mechanical/M-1304"),
        formula=_formula,
    )
)
