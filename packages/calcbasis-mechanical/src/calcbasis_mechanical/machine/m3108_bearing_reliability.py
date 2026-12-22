"""mechanical/M-3108 — life of rolling bearings at any reliability (Weibull distribution)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import WEIBULL_SLOPE, iso_281, positive

CALC_ID = "mechanical/M-3108"

LOG_90 = math.log(100.0 / 90.0)
SLOPE = Param(
    "weibull_slope",
    "Slope of the Weibull distribution of the bearing lives.",
    symbol="e",
    default=WEIBULL_SLOPE,
    default_reason="value behind the reliability factors of ISO 281:1990/Amd 2",
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=10.0,
    soft_min=0.7,
    soft_max=3.5,
    range_reason="ISO 281:1990/Amd 2 works with 1.5; slopes far from it need test results behind them",
)
WEIBULL = iso_281(
    "amendment 2, table 1 and equation (A.1)",
    "a_1 = [ln(100/S)/ln(100/90)]^(1/e) with e = 1.5, given there for 90 to 99 %. The same two-parameter Weibull "
    "distribution is used here for other reliabilities.",
)


def _formula(v, ctx):
    life, slope = v["basic_life"], v["weibull_slope"]
    if v["reliability"] is None and v["service_time"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: nothing to calculate.",
            hint="Give reliability to get a life, service_time to get a reliability, or both.",
        )
    characteristic = life / LOG_90 ** (1.0 / slope)
    out = {
        "median_life": characteristic * math.log(2.0) ** (1.0 / slope),
        "mean_life": characteristic * math.gamma(1.0 + 1.0 / slope),
    }
    if v["reliability"] is not None:
        out["reliability_factor"] = (math.log(100.0 / v["reliability"]) / LOG_90) ** (1.0 / slope)
        out["life_at_reliability"] = out["reliability_factor"] * life
        if v["reliability"] > 99.0:
            ctx.warn(
                "extrapolated",
                "ISO 281:1990/Amd 2 gives reliability factors up to 99 %; above that the distribution is extrapolated.",
            )
    time = v["service_time"]
    if time is not None:
        exponent = LOG_90 * (time / life) ** slope
        count = v["number_of_bearings"]
        out["reliability_at_time"] = math.exp(-exponent) * 100.0
        out["expected_failures"] = -math.expm1(-exponent) * count
        out["no_failure_probability"] = math.exp(-exponent * count) * 100.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rolling bearing life and reliability (Weibull distribution)",
        version="1.0.0",
        summary=(
            "Life that a given share of rolling bearings reaches, from the L10 life and the Weibull distribution, and "
            "the other way round the share that survives a service time, with the number of failures to expect in a "
            "group of bearings."
        ),
        keywords=(
            "bearing reliability",
            "Weibull distribution",
            "reliability factor a1",
            "L1 life",
            "L50 life",
            "failure probability",
            "median life",
            "ISO 281",
            "轴承可靠度",
            "威布尔分布",
            "可靠度系数",
            "失效概率",
            "轴承寿命",
        ),
        inputs=(
            positive("basic_life", "Basic rating life L10 of the bearing, from mechanical/M-3101.", "h", "L_10", True),
            Param(
                "reliability",
                "Share of bearings that must reach the life, in percent (gives the life).",
                unit="percent",
                symbol="S",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=99.99,
                range_reason="no finite life has a reliability of 100 %",
            ),
            positive("service_time", "Running time (gives the reliability).", "h", "t"),
            Param(
                "number_of_bearings",
                "Number of equal bearings in service.",
                symbol="N",
                default=1.0,
                default_reason="one bearing",
                hard_min=1.0,
                whole=True,
            ),
            SLOPE,
        ),
        outputs=(
            Output("life_at_reliability", "Life reached by the share S.", "h", "L_S"),
            Output("reliability_factor", "Life adjustment factor for reliability.", "1", "a_1"),
            Output("reliability_at_time", "Share of bearings still running after the time t.", "percent", "S_t"),
            Output("expected_failures", "Failures to expect among N bearings.", "1", "N_f"),
            Output("no_failure_probability", "Chance that none of the N bearings fails.", "percent", "S_N"),
            Output("median_life", "Life that half of the bearings reach.", "h", "L_50"),
            Output("mean_life", "Mean life.", "h", "L_m"),
        ),
        formulas=(
            "a_1 = [ln(100/S)/ln(100/90)]^(1/e)",
            "L_S = a_1·L_10",
            "S_t = 100·exp[−ln(100/90)·(t/L_10)^e]",
            "N_f = N·(1 − S_t/100)",
            "S_N = 100·(S_t/100)^N",
            "L_m = L_10·Γ(1 + 1/e)/[ln(100/90)]^(1/e)",
        ),
        assumptions=(
            "Lives follow a two-parameter Weibull distribution through L10; the bearings fail by rolling fatigue "
            "and independently of each other.",
        ),
        limitations=(
            "Wear, dirt, poor lubrication and mounting faults are not in the distribution, although they end the "
            "life of many bearings.",
            "ISO 281:2007 replaced the edition used here; its reliability factors were not read.",
        ),
        sources=(WEIBULL,),
        related=("mechanical/M-3101", "mechanical/M-3107", "mechanical/M-3109"),
        formula=_formula,
    )
)
