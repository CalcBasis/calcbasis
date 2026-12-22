"""mechanical/L-1007 — return periods for climatic actions during execution, EN 1991-1-6 Table 3.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_accidental import en1991_1_6
from ._en_wind import en1991_1_4
from .l1006_return_period_conversion import probability_factor

CALC_ID = "mechanical/L-1007"

# nominal duration -> return period in years
RETURN_PERIOD = {"up_to_3_days": 2.0, "up_to_3_months": 5.0, "up_to_1_year": 10.0, "over_1_year": 50.0}
SHAPE, EXPONENT = 0.2, 0.5  # K and n of EN 1991-1-4 4.2(2)P Notes 4 and 5


def _formula(v, ctx):
    years = RETURN_PERIOD[v["duration"]]
    p = 1.0 / years
    c_prob = probability_factor(p, SHAPE, EXPONENT)
    out = {"return_period": years, "annual_probability": p, "wind_probability_factor": c_prob}
    speed = v["basic_wind_velocity"]
    if speed is not None:
        reduced = c_prob * speed
        if v["duration"] in ("up_to_3_days", "up_to_3_months"):
            if v["minimum_wind_velocity"] > speed:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the minimum wind velocity is above the 50-year velocity.",
                    hint="Lower minimum_wind_velocity to the value of the National Annex or the project.",
                )
            if reduced < v["minimum_wind_velocity"]:
                reduced = v["minimum_wind_velocity"]
                ctx.warn("minimum_wind_velocity", "The minimum wind velocity during execution governs.")
        out["execution_wind_velocity"] = reduced
    if v["duration"] == "up_to_3_days":
        ctx.warn(
            "short_phase", "Up to 3 days: only with reliable weather forecasts and organisational measures on site."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Return period for climatic actions during construction (EN 1991-1-6)",
        version="1.0.0",
        summary="Recommended return period of wind, snow and temperature for a construction phase or temporary structure by its nominal duration (EN 1991-1-6 Table 3.1), with the reduced basic wind velocity.",
        keywords=(
            "EN 1991-1-6",
            "construction stage",
            "temporary structure",
            "execution phase",
            "return period",
            "reduced wind speed during erection",
            "施工期重现期",
            "临时结构风速折减",
            "欧标施工阶段",
        ),
        inputs=(
            Param("duration", "Nominal duration of the design situation.", kind="choice", choices=tuple(RETURN_PERIOD)),
            Param(
                "basic_wind_velocity",
                "Basic wind velocity with a return period of 50 years.",
                unit="m/s",
                symbol="v_b",
                required=False,
                hard_max=100.0,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "minimum_wind_velocity",
                "Minimum basic wind velocity for durations up to 3 months.",
                unit="m/s",
                symbol="v_min",
                hard_min=0.0,
                hard_max=100.0,
                default=20.0,
                default_reason="Recommended in EN 1991-1-6 3.1(5) Note 2.",
            ),
        ),
        outputs=(
            Output("return_period", "Recommended return period.", "year", "R"),
            Output("annual_probability", "Annual probability of exceedance.", "1", "p"),
            Output("wind_probability_factor", "Factor on the 50-year basic wind velocity.", "1", "c_prob"),
            Output("execution_wind_velocity", "Basic wind velocity for the phase.", "m/s", "v_b,exe"),
        ),
        formulas=(
            "R = 2, 5, 10, 50 years for ≤ 3 days, ≤ 3 months, ≤ 1 year, > 1 year",
            "p = 1/R",
            "c_prob = [(1 − K ln(−ln(1 − p)))/(1 − K ln(−ln 0.98))]^n, K = 0.2, n = 0.5",
            "v_b,exe = c_prob v_b ≥ v_min for ≤ 3 months",
        ),
        assumptions=("The annual probability is taken as 1/R.",),
        limitations=(
            "Snow and temperature have their own conversion to other return periods; for temperature use mechanical/L-5403.",
            "A seasonal factor is not included.",
        ),
        sources=(
            en1991_1_6(
                "3.1(5), Table 3.1 and Notes 1 to 3",
                "Return periods 2, 5, 10 and 50 years; minimum wind velocity 20 m/s for up to 3 months.",
            ),
            en1991_1_4("4.2(2)P Notes 4 and 5, expression (4.2)", "Probability factor with K = 0.2 and n = 0.5."),
        ),
        related=(
            "mechanical/L-1006",
            "mechanical/L-3001",
            "mechanical/L-5403",
            "mechanical/L-9201",
        ),
        formula=_formula,
    )
)
