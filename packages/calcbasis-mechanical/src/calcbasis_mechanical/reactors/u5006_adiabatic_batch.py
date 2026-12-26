"""mechanical/U-5006 — adiabatic batch reactor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LECTURE_HOT_BATCH, ZERO, one_of, positive, scope_error, temperature
from ._thermal import HOT_KINETICS, HotRate, gauss, highest, march

CALC_ID = "mechanical/U-5006"


def _formula(v, ctx):
    rate = HotRate(CALC_ID, v)
    t0 = v["start_temperature"] + ZERO
    if t0 + rate.rise <= 0.0:
        raise scope_error(CALC_ID, "the mixture would cool below absolute zero.", "Check the heat of reaction.")
    if rate.speed(t0) <= 0.0 or rate.speed(t0 + rate.rise) <= 0.0:
        raise scope_error(CALC_ID, "the reaction does not run at this temperature.", "Raise the temperature.")

    # w = −ln(1 − X) keeps the end of the reaction smooth.
    def slowness(w):
        x = -math.expm1(-w)
        return math.exp(-w) / (rate.speed(t0 + rate.rise * x) * rate.law.shape(x))

    if one_of(CALC_ID, v, ("conversion", "time")) == "conversion":
        x = v["conversion"]
        end = -math.log1p(-x)
        time = gauss(slowness, 0.0, end, 2000)
    else:
        time = v["time"]
        end = march(slowness, -math.log(1e-4), time)
        if end is None:
            raise scope_error(CALC_ID, "more than 99.99 % has reacted by then.", "Ask for a shorter time.")
        x = -math.expm1(-end)

    def warming(y):
        return rate.rise * rate.speed(t0 + rate.rise * y) * rate.law.shape(y)

    out = {
        "time_result": time,
        "conversion_result": x,
        "temperature_result": t0 + rate.rise * x - ZERO,
        "rise_full": rate.rise,
        "time_isothermal": rate.law.integral(x) / rate.speed(t0),
    }
    if rate.rise > 0.0:
        y = highest(warming, 0.0, x)
        out["fastest_rise"], out["fastest_temperature"] = warming(y), t0 + rate.rise * y - ZERO
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Adiabatic batch reactor: time and temperature",
        version="1.0.0",
        summary=(
            "Time to a conversion, or conversion after a time, of a batch without cooling whose temperature rises "
            "with the reaction, with the fastest rise of the temperature and when it comes."
        ),
        keywords=(
            "adiabatic batch reactor time",
            "batch reactor temperature profile",
            "self-heating reaction",
            "thermal runaway batch",
            "time to maximum rate",
            "绝热间歇釜",
            "反应时间",
            "自加速",
            "升温速率",
            "热失控",
            "间歇反应温度",
        ),
        inputs=(
            *HOT_KINETICS,
            temperature("start_temperature", "Temperature at the start.", "t_0"),
            Param(
                "conversion",
                "Wanted conversion. Give this or the time.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
                required=False,
            ),
            positive("time", "Time since the start.", "min", "t_g", required=False),
        ),
        outputs=(
            Output("time_result", "Time.", "min", "θ"),
            Output("conversion_result", "Conversion.", "1", "X"),
            Output("temperature_result", "Temperature at the end.", "degC", "t"),
            Output("rise_full", "Adiabatic rise at complete conversion.", "delta_degC", "Δ t_ad"),
            Output("time_isothermal", "Time to the same conversion if the start temperature were kept.", "min", "θ_i"),
            Output("fastest_rise", "Fastest rise of the temperature up to the end.", "delta_degC/min", "w_m"),
            Output("fastest_temperature", "Temperature at the fastest rise.", "degC", "t_m"),
        ),
        formulas=(
            "s = s_R·exp[(E_a/R)·(1/T_R − 1/T)], s_R = k·C_A0^(n−1) = r_0/C_A0",
            "g = (1 − X)^n, Δt_ad = 1000·(−ΔH)·C_A0/(ρ·c_p)",
            "t = t_0 + X·Δt_ad",
            "θ = ∫dX/[s(T)·g(X)] from 0 to X",
            "w = Δt_ad·s(T)·g(X)",
        ),
        assumptions=(
            (
                "One reaction of A with a power law, constant density and specific heat capacity, heat of reaction "
                "independent of the temperature."
            ),
            "No cooling, no losses, and the vessel wall takes up no heat.",
        ),
        limitations=(
            ("Decomposition at higher temperatures is not in it. Compare the end temperature with calorimetric tests."),
            "Boiling, pressure and gas set free are left out.",
        ),
        sources=(LECTURE_HOT_BATCH,),
        related=(
            "mechanical/U-3001",
            "mechanical/U-1106",
            "mechanical/U-5009",
            "mechanical/U-5004",
        ),
        formula=_formula,
    )
)
