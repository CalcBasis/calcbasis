"""mechanical/H-2104 — ground temperature over the year."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._transient import AHTT_SEMI, SOLID, diffusivity

CALC_ID = "mechanical/H-2104"


YEAR = 365.0


def _formula(v, ctx):
    omega = 2.0 * math.pi / YEAR
    damping_depth = math.sqrt(2.0 * diffusivity(v) * 86400.0 / omega)
    phase = v["depth"] / damping_depth
    mean, swing = v["mean_temperature"], v["amplitude"] * math.exp(-min(phase, 700.0))
    if mean - v["amplitude"] < -273.15:
        raise scope_error(CALC_ID, "the surface falls below absolute zero.", "Check mean and amplitude.")
    delay = phase / omega
    out = {
        "lowest_temperature": mean - swing,
        "highest_temperature": mean + swing,
        "lowest_day": (v["coldest_day"] + delay) % YEAR,
        "highest_day": (v["coldest_day"] + delay + YEAR / 2.0) % YEAR,
        "delay": delay,
        "damping_depth": damping_depth,
    }
    if v["day"] is not None:
        out["temperature"] = mean - swing * math.cos(omega * (v["day"] - v["coldest_day"]) - phase)
    if v["temperature_limit"] is not None:
        room = mean - v["temperature_limit"]
        if room <= 0.0:
            raise scope_error(CALC_ID, "the ground is below the limit at every depth.", "Lower the limit.")
        out["limit_depth"] = damping_depth * math.log(max(v["amplitude"] / room, 1.0))
        if out["lowest_temperature"] < v["temperature_limit"]:
            ctx.warn("below_limit", "The ground falls below the limit at this depth in some part of the year.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ground temperature at a depth from the air temperature over the year",
        version="1.0.0",
        summary=(
            "Temperature of undisturbed ground at any depth and day of the year from the yearly mean and swing of "
            "the air temperature, with the warmest and coldest value, the day they occur and the depth that stays "
            "above a limit such as freezing."
        ),
        keywords=(
            "ground temperature depth year",
            "undisturbed soil temperature",
            "soil temperature from air temperature",
            "buried pipe soil temperature",
            "annual temperature wave ground",
            "土壤温度 深度",
            "地温计算",
            "由气温推算地温",
            "埋管处土壤温度",
            "地温年变化",
        ),
        inputs=(
            temperature(
                "mean_temperature",
                "Mean temperature of the ground surface over the year; about that of the air when little snow lies.",
                "t_m",
            ),
            positive(
                "amplitude", "Half the difference between the warmest and the coldest month.", "delta_degC", "Δt_0"
            ),
            Param(
                "coldest_day",
                "Day of the year on which the surface is coldest.",
                unit="1",
                symbol="n_0",
                required=False,
                default=20.0,
                default_reason="late January on the northern hemisphere; about 200 on the southern",
                hard_min=0.0,
                hard_max=366.0,
            ),
            Param(
                "day",
                "Day of the year whose temperature is wanted.",
                unit="1",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_max=366.0,
            ),
            Param("depth", "Depth below the ground.", unit="m", symbol="x", hard_min=0.0),
            *SOLID,
            temperature(
                "temperature_limit", "Lowest temperature allowed, such as 0 °C for a water pipe.", "t_l", required=False
            ),
        ),
        outputs=(
            Output("temperature", "Temperature at the depth on that day.", "degC", "t_x"),
            Output("lowest_temperature", "Lowest temperature of the year at the depth.", "degC", "t_n"),
            Output("highest_temperature", "Highest temperature of the year at the depth.", "degC", "t_h"),
            Output("lowest_day", "Day of the year on which the depth is coldest.", "1", "n_n"),
            Output("highest_day", "Day of the year on which the depth is warmest.", "1", "n_h"),
            Output("delay", "Delay behind the surface.", "day", "τ_x"),
            Output("damping_depth", "Depth at which 37 % of the swing is left.", "m", "d_p"),
            Output("limit_depth", "Depth from which the ground never falls below the limit.", "m", "x_l"),
        ),
        formulas=(
            "ω = 2·π/365 per day, α = k/(ρ·c), d_p = √(2·α/ω)",
            "t_x = t_m − Δt_0·exp(−x/d_p)·cos(ω·(n − n_0) − x/d_p)",
            "t_n = t_m − Δt_0·exp(−x/d_p), t_h = t_m + Δt_0·exp(−x/d_p)",
            "τ_x = x/(d_p·ω), n_n = n_0 + τ_x, n_h = n_n + 182.5, both counted within 365 days",
            "x_l = d_p·ln(Δt_0/(t_m − t_l))",
        ),
        assumptions=(
            "The surface follows a sine over the year; heat flows only up and down.",
            "The soil is alike at all depths and does not change over the year.",
        ),
        limitations=(
            (
                "Freezing of the water in the soil slows the frost down and is not covered, so the depth is on the "
                "safe side in wet soil."
            ),
            (
                "Snow, buildings, roads and buried warm pipes change the temperature. The frost depth for foundations "
                "follows the code: mechanical/C-1008."
            ),
        ),
        sources=(AHTT_SEMI,),
        related=(
            "mechanical/H-2103",
            "mechanical/P-812",
            "mechanical/C-1008",
        ),
        formula=_formula,
    )
)
