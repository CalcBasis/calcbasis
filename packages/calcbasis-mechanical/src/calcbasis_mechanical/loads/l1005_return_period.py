"""mechanical/L-1005 — return period, annual probability and probability of exceedance in a design life."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1005"

THEORY = Source(
    title="Probability of exceedance of independent annual maxima (Bernoulli trials)",
    license_status="own_derivation",
    note="Standard probability theory: with an annual probability of exceedance p the mean return period is "
    "1/p, and the probability of at least one exceedance in n independent years is 1 − (1 − p)^n. The two "
    "published check values, 475 years for 10 % in 50 years and 2475 years for 2 % in 50 years, are the "
    "return periods quoted by seismic design codes for those probabilities.",
)


def _formula(v, ctx):
    period, annual, lifetime, life = (
        v["return_period"],
        v["annual_probability"],
        v["lifetime_probability"],
        v["design_life"],
    )
    given = [name for name, x in (("return_period", period), ("annual_probability", annual),
                                  ("lifetime_probability", lifetime)) if x is not None]  # fmt: skip
    if len(given) != 1:
        raise CalcError(
            "missing_input" if not given else "conflicting_inputs",
            f"{CALC_ID}: give exactly one of return_period, annual_probability and lifetime_probability; "
            f"{len(given)} were given.",
            hint="The other two are results. lifetime_probability also needs design_life.",
        )
    if lifetime is not None:
        if life is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: lifetime_probability needs design_life, the number of years it refers to.",
                hint="For example lifetime_probability 0.10 with design_life 50 year.",
            )
        annual = 1.0 - (1.0 - lifetime) ** (1.0 / life)
        period = 1.0 / annual
    elif period is not None:
        annual = 1.0 / period
    else:
        period = 1.0 / annual
    out = {"return_period": period, "annual_probability": annual}
    if life is not None:
        out["lifetime_probability"] = 1.0 - (1.0 - annual) ** life
        out["expected_exceedances"] = life * annual
        if life >= period:
            ctx.warn(
                "design_life_not_below_return_period",
                f"The design life ({life:g} years) is not shorter than the return period ({period:g} years): "
                f"the event is more likely than not to be exceeded ({out['lifetime_probability']:.0%}).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Return period and probability of exceedance",
        version="1.0.0",
        summary=(
            "Converts between the mean return period of a load (wind, snow, flood, earthquake), its annual "
            "probability of exceedance and the probability that it is exceeded at least once in a design "
            "life. Give any one of the three; with a design life it also returns the probability over that "
            "life. Years are treated as independent, so it is the standard relation behind statements such as "
            "a 10 % probability in 50 years being a 475-year event."
        ),
        keywords=(
            "return period",
            "annual probability of exceedance",
            "mean recurrence interval",
            "MRI",
            "design life",
            "475 year",
            "50-year wind",
            "probability of exceedance",
            "重现期",
            "年超越概率",
            "设计使用年限",
            "超越概率",
            "五十年一遇",
            "百年一遇",
        ),
        inputs=(
            Param(
                "return_period",
                "Mean return period (mean recurrence interval). Give this, annual_probability or lifetime_probability.",
                unit="year",
                symbol="T",
                required=False,
                hard_min=1.0,
                hard_min_exclusive=True,
            ),
            Param(
                "annual_probability",
                "Probability that the value is exceeded in any one year.",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999999,
            ),
            Param(
                "lifetime_probability",
                "Probability of at least one exceedance during design_life.",
                symbol="P_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999999,
            ),
            Param(
                "design_life",
                "Period the lifetime probability refers to (design working life, exposure period). Optional "
                "unless lifetime_probability is given.",
                unit="year",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("return_period", "Mean return period.", "year", "T"),
            Output("annual_probability", "Annual probability of exceedance.", "1", "p"),
            Output("lifetime_probability", "Probability of at least one exceedance in the design life.", "1", "P_n"),
            Output("expected_exceedances", "Mean number of exceedances in the design life, n·p.", "1"),
        ),
        formulas=(
            "p = 1/T",
            "P_n = 1 − (1 − p)^n",
            "T = 1/(1 − (1 − P_n)^(1/n))",
        ),
        assumptions=(
            "The annual maxima of different years are independent and have the same distribution.",
            "The return period is the mean interval between exceedances, not a fixed interval.",
        ),
        limitations=(
            "It says nothing about the size of the load for another return period; that needs the "
            "distribution of the annual maxima (see mechanical/L-1006 for wind and snow).",
        ),
        sources=(THEORY,),
        related=("mechanical/L-1006",),
        formula=_formula,
    )
)
