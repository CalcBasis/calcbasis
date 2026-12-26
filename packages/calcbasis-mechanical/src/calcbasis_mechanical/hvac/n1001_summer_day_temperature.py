"""mechanical/N-1001 — outdoor temperature over a summer day."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_LOADS, scope_error

CALC_ID = "mechanical/N-1001"


BETA = (
    -0.35,
    -0.38,
    -0.42,
    -0.45,
    -0.47,
    -0.41,
    -0.28,
    -0.12,
    0.03,
    0.16,
    0.29,
    0.40,
    0.48,
    0.52,
    0.51,
    0.43,
    0.39,
    0.28,
    0.14,
    0.00,
    -0.10,
    -0.17,
    -0.23,
    -0.26,
)  # hours 1 to 24


def _formula(v, ctx):
    warm, mean = v["design_temperature"], v["daily_mean"]
    if warm < mean:
        raise scope_error(CALC_ID, "the design temperature is below the mean of the day.", "Check the two values.")
    swing = (warm - mean) / 0.52
    if swing > 25.0:
        ctx.warn("large_range", "A daily range above 25 K is unusual: check the two temperatures.")
    factor = BETA[int(v["hour"]) - 1]
    return {
        "temperature": mean + factor * swing,
        "factor": factor,
        "daily_range": swing,
        "lowest": mean + min(BETA) * swing,
        "highest": mean + max(BETA) * swing,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Outdoor temperature at any hour of the summer design day (GB 50736)",
        version="1.0.0",
        summary=(
            "Temperature outdoors at an hour of the design day for air conditioning, from the design temperature "
            "and the mean of the day after clause 4.1.11 of GB 50736, with the daily range, the coolest and the "
            "warmest hour."
        ),
        keywords=(
            "hourly outdoor temperature",
            "summer design day",
            "daily temperature range",
            "outdoor design temperature by hour",
            "夏季空调室外计算逐时温度",
            "日较差",
            "逐时温度",
            "室外计算温度",
        ),
        inputs=(
            Param(
                "design_temperature",
                "Design dry bulb temperature outdoors for air conditioning in summer (not kept for 50 hours a year).",
                unit="degC",
                symbol="t_wg",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "daily_mean",
                "Mean temperature of the design day (not kept on 5 days a year).",
                unit="degC",
                symbol="t_wp",
                hard_min=-10.0,
                hard_max=55.0,
            ),
            Param("hour", "Hour of the day, 1 to 24.", symbol="τ_h", hard_min=1.0, hard_max=24.0, whole=True),
        ),
        outputs=(
            Output("temperature", "Outdoor temperature at this hour.", "degC", "t_sh"),
            Output("factor", "Factor of the hour.", "1", "β"),
            Output("daily_range", "Daily range of the temperature.", "delta_degC", "Δt_r"),
            Output("lowest", "Temperature of the coolest hour, 5 o’clock.", "degC", "t_min"),
            Output("highest", "Temperature of the warmest hour, 14 o’clock.", "degC", "t_max"),
        ),
        formulas=(
            "Δt_r = (t_wg − t_wp)/0.52",
            "t_sh = t_wp + β·Δt_r",
            "t_min = t_wp − 0.47·Δt_r, t_max = t_wp + 0.52·Δt_r",
        ),
        assumptions=("The day follows the same course everywhere; β comes from table 4.1.11 of the code.",),
        limitations=(
            "The hours are those of the table, for places in China. Elsewhere the course can be shifted.",
            "Sun on walls and roofs is not included: see mechanical/H-7006.",
        ),
        sources=(GB_50736_LOADS,),
        related=(
            "mechanical/H-7006",
            "mechanical/N-2101",
        ),
        formula=_formula,
    )
)
