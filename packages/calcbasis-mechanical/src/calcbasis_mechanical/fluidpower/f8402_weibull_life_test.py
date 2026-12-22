"""mechanical/F-8402 — B10 life of components from a life test."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

NIST_WEIBULL = Source(
    title="NIST/SEMATECH e-Handbook of Statistical Methods, 8.2.2.1 Probability plotting",
    publisher="National Institute of Standards and Technology",
    license_status="public_domain",
    section="Plotting positions and the worked Weibull example",
    url="https://itl.nist.gov/div898/handbook/apr/section2/apr221.htm",
    note="Read for the plotting position (i − 0.3)/(n + 0.4), the straight line through the logarithms and the example of "
    "20 units with ten failures (slope 1.46, characteristic life 657 hours). ISO 19973-1, the life test standard for "
    "pneumatic components, was not read.",
)

CALC_ID = "mechanical/F-8402"


def _formula(v, ctx):
    lives = sorted(r["life"] for r in v["failures"])
    count = len(lives)
    tested = v["tested_units"] if v["tested_units"] is not None else count
    if tested < count:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {count} failures were given but only {tested:g} units were tested. No result is returned.",
            hint="tested_units counts all units, those that failed and those that did not.",
        )
    if lives[-1] <= lives[0] * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: all units failed at the same life, so no line can be drawn. No result is returned.",
            hint="Give failures at different lives.",
        )
    x = [math.log(t) for t in lives]
    y = [math.log(-math.log(1.0 - (i + 0.7) / (tested + 0.4))) for i in range(count)]
    xm, ym = sum(x) / count, sum(y) / count
    sxx = sum((a - xm) ** 2 for a in x)
    sxy = sum((a - xm) * (b - ym) for a, b in zip(x, y, strict=True))
    syy = sum((b - ym) ** 2 for b in y)
    shape = sxy / sxx
    scale = math.exp(xm - ym / shape)
    out = {
        "b10_life": scale * (-math.log(0.9)) ** (1.0 / shape),
        "shape": shape,
        "characteristic_life": scale,
        "median_life": scale * math.log(2.0) ** (1.0 / shape),
        "coefficient_of_determination": sxy**2 / (sxx * syy),
    }
    if shape > 0.1:
        out["mean_life"] = scale * math.gamma(1.0 + 1.0 / shape)
    target = v["target_life"]
    if target is not None:
        out["reliability_at_target"] = math.exp(-((target / scale) ** shape))
    if count < 5:
        ctx.warn("few_failures", "With fewer than five failures the line and the B10 life are very uncertain.")
    if shape < 1.0:
        ctx.warn("early_failures", "The shape is below 1: units fail early, a sign of faults in making, not of wear.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="B10 life from a life test: Weibull line through the failures",
        version="1.0.0",
        summary=(
            "Fits a Weibull distribution to the failures of a life test of valves, cylinders or seals, also when "
            "some units did not fail, and gives the B10 life, the shape, the characteristic, median and mean life "
            "and the reliability at a wanted life."
        ),
        keywords=(
            "B10 life test Weibull",
            "Weibull plot failures",
            "median rank regression",
            "valve life test evaluation",
            "characteristic life shape parameter",
            "威布尔 寿命试验",
            "B10 寿命 试验数据",
            "中位秩 回归",
            "可靠性试验 数据处理",
            "形状参数 特征寿命",
        ),
        inputs=(
            Param(
                "failures",
                "Lives of the units that failed, in any unit (cycles, hours, km), always the same one.",
                kind="table",
                fields=(positive("life", "Life at the failure.", "1", "t_i"),),
                min_rows=2,
                max_rows=200,
            ),
            Param(
                "tested_units",
                "All units in the test. Those that did not fail ran at least as long as the last failure.",
                symbol="n",
                required=False,
                default_reason="all units failed",
                hard_min=2.0,
                whole=True,
            ),
            positive("target_life", "Life to find the reliability for, in the same unit.", "1", "t_s", required=False),
        ),
        outputs=(
            Output("b10_life", "Life that 10 % of the units do not reach.", "1", "B_10"),
            Output("shape", "Shape of the distribution (slope of the line).", "1", "β"),
            Output("characteristic_life", "Characteristic life, 63.2 % have failed.", "1", "η"),
            Output("median_life", "Life that half of the units reach.", "1", "B_50"),
            Output("mean_life", "Mean life.", "1", "t_m"),
            Output("coefficient_of_determination", "How well the points fit the line, 1 is a perfect fit.", "1", "R²"),
            Output("reliability_at_target", "Share of units that reach the wanted life.", "1", "R_s"),
        ),
        formulas=(
            "F_i = (i − 0.3)/(n + 0.4), t_1 ≤ t_2 ≤ …",
            "x_i = ln t_i, y_i = ln[−ln(1 − F_i)]",
            "β = Σ(x_i − x_m)·(y_i − y_m)/Σ(x_i − x_m)²",
            "η = exp(x_m − y_m/β)",
            "B_10 = η·(−ln 0.9)^(1/β), B_50 = η·(ln 2)^(1/β)",
            "t_m = η·Γ(1 + 1/β)",
            "R_s = exp[−(t_s/η)^β], R² = [Σ(x_i − x_m)(y_i − y_m)]²/[Σ(x_i − x_m)²·Σ(y_i − y_m)²]",
        ),
        assumptions=(
            ("All units are alike, were tested alike and fail for the same reason."),
            ("Units without a failure ran at least as long as the last one that failed."),
        ),
        limitations=(
            (
                "The result is the best estimate, not a value with a confidence limit; standards for ratings ask "
                "for one."
            ),
            (
                "The line is fitted on the failure share, as NIST does. Programs that fit on the life instead "
                "give a somewhat larger shape."
            ),
        ),
        sources=(NIST_WEIBULL,),
        related=("mechanical/F-8401",),
        formula=_formula,
    )
)
