"""mechanical/U-5003 — cooled stirred tank reactor."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import LECTURE_STEADY_STATES, ZERO, nonnegative, one_of, positive, scope_error, temperature
from ._thermal import HOT_KINETICS, HotRate

CALC_ID = "mechanical/U-5003"


def _formula(v, ctx):
    rate = HotRate(CALC_ID, v)
    t0, tc, x = v["feed_temperature"] + ZERO, v["coolant_temperature"] + ZERO, v["conversion"]
    stream = v["flow"] * v["density"] * v["specific_heat"] / 3.6  # W/K
    if one_of(CALC_ID, v, ("temperature", "area")) == "temperature":
        t = v["temperature"] + ZERO
        duty = stream * (rate.rise * x - (t - t0))
        if abs(duty) <= 1e-12 * stream * t:
            area = 0.0
        elif duty * (t - tc) <= 0.0:
            raise scope_error(
                CALC_ID,
                "the coolant is on the wrong side: "
                + ("the tank needs heat." if duty < 0.0 else "the tank needs cooling."),
                "Change coolant_temperature, temperature or feed_temperature.",
            )
        else:
            area = duty / (v["heat_transfer"] * (t - tc))
        ratio = v["heat_transfer"] * area / stream
    else:
        area = v["area"]
        ratio = v["heat_transfer"] * area / stream
        t = (t0 + rate.rise * x + ratio * tc) / (1.0 + ratio)
        if t <= 0.0:
            raise scope_error(CALC_ID, "the tank would cool below absolute zero.", "Heat the feed.")
    speed = rate.speed(t)
    if speed <= 0.0:
        raise scope_error(CALC_ID, "the reaction does not run at this temperature.", "Raise the temperature.")
    tau = x / (speed * rate.law.shape(x))
    out = {
        "temperature_result": t - ZERO,
        "volume": v["flow"] * tau / 60.0,
        "space_time": tau,
        "area_result": area,
        "heat_released": stream * rate.rise * x / 1000.0,
        "heat_feed": stream * (t - t0) / 1000.0,
        "heat_removal": v["heat_transfer"] * area * (t - tc) / 1000.0,
        "cooling_ratio": ratio,
    }
    if rate.rise > 0.0:
        slope = x * rate.slope / t**2 / (1.0 + rate.order * x / (1.0 - x))
        out["slope_ratio"] = (1.0 + ratio) / (rate.rise * slope)
        if out["slope_ratio"] < 1.0:
            ctx.warn("unstable", "This steady state is unstable: the tank runs cold or hot by itself without control.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooled stirred tank reactor: volume and heat transfer area",
        version="1.0.0",
        summary=(
            "Volume, cooling duty and heat transfer area of a continuous stirred tank with jacket or coil for a "
            "wanted conversion and temperature, or its temperature for a given area, with a check whether the "
            "steady state is stable."
        ),
        keywords=(
            "CSTR with heat exchange",
            "cooled stirred tank design",
            "jacket area CSTR",
            "CSTR stability slope condition",
            "heat transfer area reactor",
            "带夹套连续釜",
            "盘管冷却",
            "换热面积",
            "连续釜设计",
            "热稳定性",
        ),
        inputs=(
            *HOT_KINETICS,
            positive("flow", "Volume flow of the feed.", "m**3/h", "q"),
            temperature("feed_temperature", "Temperature of the feed.", "t_0"),
            positive("heat_transfer", "Overall heat transfer coefficient of the jacket or coil.", "W/(m**2*K)", "U"),
            temperature("coolant_temperature", "Temperature of the coolant.", "t_c"),
            Param(
                "conversion",
                "Wanted conversion.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
            ),
            temperature("temperature", "Wanted temperature of the tank, for the area.", "t_g", required=False),
            nonnegative("area", "Heat transfer area, for the temperature.", "m**2", "A_g", required=False),
        ),
        outputs=(
            Output("temperature_result", "Temperature of the tank.", "degC", "t"),
            Output("volume", "Volume of the mixture.", "m**3", "V"),
            Output("space_time", "Space time.", "min", "τ"),
            Output("area_result", "Heat transfer area.", "m**2", "A_h"),
            Output("heat_released", "Heat released by the reaction.", "kW", "Q_r"),
            Output("heat_feed", "Heat taken up by the feed.", "kW", "Q_f"),
            Output("heat_removal", "Heat taken out by the coolant.", "kW", "Q"),
            Output("cooling_ratio", "Heat transfer per kelvin over the heat capacity flow of the feed.", "1", "κ"),
            Output(
                "slope_ratio",
                (
                    "Rise of the heat removal over the rise of the heat release with the temperature: below 1 the state "
                    "is unstable."
                ),
                "1",
                "m_s",
            ),
        ),
        formulas=(
            "s = s_R·exp[(E_a/R)·(1/T_R − 1/T)], s_R = k·C_A0^(n−1) = r_0/C_A0",
            "g = (1 − X)^n, Δt_ad = 1000·(−ΔH)·C_A0/(ρ·c_p)",
            "τ = X/[s(T)·g(X)], V = q·τ/60",
            "Δt_ad·X = (t − t_0) + κ·(t − t_c), κ = 3.6·U·A_h/(q·ρ·c_p)",
            "Q = Q_r − Q_f = U·A_h·(t − t_c)/1000",
            "m_s = (1 + κ)/(Δt_ad·dX/dT), dX/dT = X·(E_a/(R·T²))/(1 + n·X/(1 − X))",
        ),
        assumptions=(
            (
                "One reaction of A with a power law, constant density and specific heat capacity, heat of reaction "
                "independent of the temperature."
            ),
            "The coolant has one temperature, as with a large flow or with boiling.",
            "Heat of stirring and losses are left out; mechanical/U-5001 has them.",
        ),
        limitations=(
            (
                "The slope condition is necessary for stability, but a tank can also swing around a state that "
                "fulfils it."
            ),
            "The area must fit on the vessel: mechanical/U-5012 shows how it shrinks with the size.",
        ),
        sources=(LECTURE_STEADY_STATES,),
        related=(
            "mechanical/U-5002",
            "mechanical/U-5004",
            "mechanical/U-5001",
            "mechanical/V-9603",
        ),
        formula=_formula,
    )
)
