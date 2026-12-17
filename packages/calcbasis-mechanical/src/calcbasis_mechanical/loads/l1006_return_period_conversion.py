"""mechanical/L-1006 — wind and snow values for another return period (GB 50009 E.3.4, EN 1991-1-4 4.2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1006"

GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Appendix E, E.3.4",
    note="Wind or snow pressure for a return period R from the tabulated 10-year and 100-year values, "
    "x_R = x_10 + (x_100 − x_10)(ln R/ln 10 − 1). The form of the expression was checked against a public "
    "copy of the 2012 edition whose formula text is partly garbled by OCR; the method is cited, the city "
    "table is not reproduced.",
)
EN_1991_1_4 = Source(
    title="EN 1991-1-4:2005, Eurocode 1: Actions on structures — Part 1-4: Wind actions",
    publisher="CEN",
    license_status="method_cited",
    section="4.2(2)P Note 4, expression (4.2)",
    note="Probability factor c_prob on the basic wind velocity for an annual probability of exceedance p "
    "other than 0.02. The recommended values K = 0.2 and n = 0.5 were read from a public copy of the "
    "2005 edition; the expression itself is written from memory and reproduces the commonly quoted "
    "c_prob ≈ 1.04 for a 100-year return period. The National Annex may set other K and n.",
)


def gb_value(x10: float, x100: float, period: float) -> float:
    return x10 + (x100 - x10) * (math.log(period) / math.log(10.0) - 1.0)


def probability_factor(p: float, k: float, n: float) -> float:
    base = (1.0 - k * math.log(-math.log(1.0 - p))) / (1.0 - k * math.log(-math.log(0.98)))
    if base <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: with K = {k:g} the expression is not positive at an "
            f"annual probability of {p:g}. No result is returned.",
            hint="The expression is meant for return periods of a few years and longer.",
        )
    return base**n


def _formula(v, ctx):
    method, period, p = v["method"], v["return_period"], v["annual_probability"]
    if (period is None) == (p is None):
        raise CalcError(
            "missing_input" if period is None else "conflicting_inputs",
            f"{CALC_ID}: give either return_period or annual_probability, not both and not neither.",
            hint="annual_probability = 1/return_period.",
        )
    if period is None:
        period = 1.0 / p
    else:
        p = 1.0 / period
    out = {"return_period": period}
    x10, x100 = v["value_10_year"], v["value_100_year"]
    if method == "gb_50009":
        if x10 is None or x100 is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: method gb_50009 needs value_10_year and value_100_year, the tabulated 10-year and "
                "100-year wind or snow pressures of the site.",
                hint="They are listed by city in GB 50009 Appendix E, Table E.5.",
            )
        if x100 < x10:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the 100-year value ({x100:g} kPa) is below the "
                f"10-year value ({x10:g} kPa). No result is returned.",
                hint="Check that the two values are not swapped.",
            )
        value = gb_value(x10, x100, period)
        x50 = gb_value(x10, x100, 50.0)
        if value <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the extrapolated value for a {period:g}-year "
                "return period is not positive. No result is returned.",
                hint="The logarithmic interpolation is not meant for return periods this short.",
            )
        out["adjusted_value"] = value
        if x50 > 0.0:
            out["ratio_to_50_year"] = value / x50
        if not 10.0 <= period <= 100.0:
            ctx.warn(
                "extrapolated_return_period",
                f"A return period of {period:g} years is outside the 10 to 100 years between the two tabulated "
                "values, so the result is an extrapolation of the logarithmic law.",
            )
    else:
        if x10 is not None or x100 is not None:
            ctx.warn(
                "values_not_used",
                "value_10_year and value_100_year belong to method gb_50009 and were not used.",
            )
        c = probability_factor(p, v["shape_parameter"], v["exponent"])
        out["probability_factor"] = c
        out["pressure_factor"] = c * c
        if period < 2.0:
            ctx.warn(
                "short_return_period",
                "EN 1991-1-4 gives the expression for adjusting the 50-year value; for a return period under "
                "2 years it is far outside the range it was fitted to.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind and snow values for another return period",
        version="1.0.0",
        summary=(
            "Adjusts a characteristic wind or snow value to a return period other than the 50 years of the "
            "codes. Method gb_50009 interpolates on the logarithm of the return period between the 10-year "
            "and 100-year pressures tabulated in GB 50009 Appendix E. Method en_1991_1_4 returns the "
            "probability factor c_prob of EN 1991-1-4 on the basic wind velocity, and its square, which is "
            "the factor on the velocity pressure."
        ),
        keywords=(
            "return period",
            "cprob",
            "probability factor",
            "GB 50009",
            "EN 1991-1-4",
            "basic wind pressure",
            "100-year wind",
            "10-year wind",
            "temporary structure wind",
            "重现期换算",
            "基本风压",
            "基本雪压",
            "百年一遇风压",
            "十年一遇风压",
            "重现期调整系数",
        ),
        inputs=(
            Param(
                "method",
                "gb_50009: logarithmic interpolation between the 10-year and 100-year pressures. en_1991_1_4: "
                "probability factor on the basic wind velocity. No default: the two use different data.",
                kind="choice",
                choices=("gb_50009", "en_1991_1_4"),
            ),
            Param(
                "return_period",
                "Target return period. Give this or annual_probability.",
                unit="year",
                symbol="R",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
            ),
            Param(
                "annual_probability",
                "Target annual probability of exceedance, 1/R.",
                symbol="p",
                required=False,
                hard_min=0.0001,
                hard_max=0.999,
            ),
            Param(
                "value_10_year",
                "Wind or snow pressure with a 10-year return period (gb_50009 only).",
                unit="kPa",
                symbol="x_10",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "value_100_year",
                "Wind or snow pressure with a 100-year return period (gb_50009 only).",
                unit="kPa",
                symbol="x_100",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shape_parameter",
                "Shape parameter K of the extreme value distribution (en_1991_1_4 only).",
                symbol="K",
                default=0.2,
                default_reason="recommended value of EN 1991-1-4 4.2(2)P Note 5; the National Annex may set another",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "exponent",
                "Exponent n (en_1991_1_4 only).",
                symbol="n",
                default=0.5,
                default_reason="recommended value of EN 1991-1-4 4.2(2)P Note 5; the National Annex may set another",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("adjusted_value", "Pressure for the target return period (gb_50009).", "kPa", "x_R"),
            Output("ratio_to_50_year", "Adjusted value over the 50-year value by the same law (gb_50009).", "1"),
            Output("probability_factor", "Factor on the basic wind velocity (en_1991_1_4).", "1", "c_prob"),
            Output("pressure_factor", "Factor on the velocity pressure, c_prob² (en_1991_1_4).", "1"),
            Output("return_period", "Return period used.", "year", "R"),
        ),
        formulas=(
            "x_R = x_10 + (x_100 − x_10)·(ln R/ln 10 − 1)",
            "c_prob = ((1 − K·ln(−ln(1 − p)))/(1 − K·ln(−ln 0.98)))^n",
            "p = 1/R",
        ),
        assumptions=(
            "gb_50009: the pressure varies linearly with the logarithm of the return period, as the code "
            "assumes between its tabulated values.",
            "en_1991_1_4: the reference is the 50-year value (p = 0.02), for which c_prob = 1.",
        ),
        limitations=(
            "Does not look up the site values; the city table of GB 50009 is not included.",
            "Not for ASCE 7, whose wind speed maps are drawn per risk category, nor for the snow rule of "
            "EN 1991-1-3 Annex D.",
            "Return periods allowed for temporary structures and execution stages are set by the codes "
            "(for example EN 1991-1-6), not by this conversion.",
        ),
        sources=(GB_50009, EN_1991_1_4),
        related=("mechanical/L-1005", "mechanical/L-4005", "mechanical/L-3005"),
        formula=_formula,
    )
)
