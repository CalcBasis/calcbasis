"""mechanical/M-7207 — temperature rise of a brake or clutch from single and repeated stops."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-7207"

HEAT = Source(
    title="Heat balance of one mass that is heated in steps and cools in between",
    license_status="own_derivation",
    note="Each stop lifts the temperature by W/(m·c). Between the stops Newton's law of cooling lets the excess over the "
    "air fall by e^(−t/τ). The sum over many stops is a geometric series.",
)


def _formula(v, ctx):
    air, start = v["air_temperature"], v["start_temperature"]
    start = air if start is None else start
    capacity = v["heated_mass"] * v["specific_heat"]
    step = 1000.0 * v["friction_work"] * v["heat_share"] / capacity
    result = {"temperature_rise": step, "first_peak": start + step}
    peak = start + step
    film, area = v["heat_transfer_coefficient"], v["cooling_area"]
    if v["cycle_time"] is not None:
        stops = v["stops"]
        loss = 0.0 if film is None or area is None else film * area / 1e6 / capacity
        fade = loss * v["cycle_time"]
        keep = math.exp(-fade)
        if fade > 0.0:
            steady = step / -math.expm1(-fade)
            many = step * math.expm1(-stops * fade) / math.expm1(-fade)
            result["steady_peak"] = air + steady
            result["steady_low"] = air + steady * keep
            result["time_constant"] = 1.0 / loss / 60.0
        else:
            many = step * stops
            ctx.warn(
                "no_cooling",
                "Without heat_transfer_coefficient and cooling_area no cooling between the stops is counted.",
            )
        peak = air + (start - air) * keep ** (stops - 1) + many
        result["peak_after_stops"] = peak
        result["mean_heat"] = v["friction_work"] * v["heat_share"] / v["cycle_time"]
    limit = v["allowable_temperature"]
    if limit is not None:
        result["temperature_margin"] = limit - peak
        if peak > limit:
            ctx.warn("too_hot", f"The mean temperature reaches {peak:.4g} °C, above the allowable {limit:g} °C.")
        elif result.get("steady_peak", peak) > limit:
            ctx.warn(
                "too_hot_later",
                f"After many more stops the temperature reaches {result['steady_peak']:.4g} °C, above the allowable {limit:g} °C.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Brake temperature after single and repeated stops",
        version="1.0.0",
        summary=(
            "Temperature rise of a brake disc, drum or clutch plate in one stop, after a number of stops with cooling in between, "
            "and in the long run."
        ),
        keywords=(
            "brake temperature",
            "brake heating",
            "repeated braking",
            "temperature rise",
            "制动温升",
            "制动器温度",
            "重复制动",
            "制动能量",
        ),
        inputs=(
            positive("friction_work", "Heat of one stop, for example from mechanical/M-7206.", "kJ", "W"),
            Param(
                "heat_share",
                "Part of the heat that goes into the heated mass; the lining takes the rest.",
                symbol="ζ",
                default=1.0,
                default_reason="all heat into the metal, on the safe side",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("heated_mass", "Mass of the disc or drum that takes up the heat.", "kg", "m"),
            positive(
                "specific_heat",
                "Specific heat of this mass.",
                "J/(kg*K)",
                "c",
                required=False,
                default=480.0,
                default_reason="steel",
            ),
            Param(
                "air_temperature",
                "Temperature of the air.",
                unit="degC",
                symbol="T_a",
                default=20.0,
                default_reason="room",
            ),
            Param(
                "start_temperature",
                "Temperature before the first stop. Leave out if it is that of the air.",
                unit="degC",
                symbol="T_0",
                required=False,
            ),
            positive(
                "cycle_time", "Time from one stop to the next. Leave out for a single stop.", "s", "t_c", required=False
            ),
            Param(
                "stops",
                "Number of stops in a row.",
                symbol="k",
                default=10,
                default_reason="ten stops",
                hard_min=1,
                hard_max=10_000_000,
                whole=True,
            ),
            positive(
                "heat_transfer_coefficient",
                "Heat transfer coefficient to the air, averaged over the cycle.",
                "W/(m**2*K)",
                "h",
                required=False,
            ),
            positive("cooling_area", "Surface that gives off heat.", "mm**2", "A", required=False),
            Param("allowable_temperature", "Allowable mean temperature.", unit="degC", symbol="T_zul", required=False),
        ),
        outputs=(
            Output("temperature_rise", "Rise in one stop.", "delta_degC", "ΔT"),
            Output("first_peak", "Temperature after the first stop.", "degC", "T_1"),
            Output("peak_after_stops", "Temperature right after the last of the given stops.", "degC", "T_k"),
            Output("steady_peak", "Highest temperature in the long run.", "degC", "T_max"),
            Output("steady_low", "Temperature just before a stop in the long run.", "degC", "T_min"),
            Output("time_constant", "Time in which the excess temperature falls to 37 %.", "min", "τ"),
            Output("mean_heat", "Mean heat flow into the mass.", "kW", "P_m"),
            Output(
                "temperature_margin",
                "Allowable temperature less the highest one of the given stops.",
                "delta_degC",
                "ΔT_r",
            ),
        ),
        formulas=(
            "ΔT = ζ·W/(m·c), T_1 = T_0 + ΔT",
            "τ = m·c/(h·A), q = e^(−t_c/τ)",
            "T_k = T_a + (T_0 − T_a)·q^(k−1) + ΔT·(1 − q^k)/(1 − q)",
            "T_max = T_a + ΔT/(1 − q), T_min = T_a + q·ΔT/(1 − q)",
            "P_m = ζ·W/t_c",
        ),
        assumptions=(
            "The mass has one temperature throughout and the stops are short compared with the time between them.",
            "The heat transfer coefficient does not change with temperature.",
        ),
        limitations=(
            "The rubbing surface gets much hotter than the mean temperature for a moment.",
            "Friction falls when the lining gets hot; take the allowable temperature from its maker.",
        ),
        sources=(HEAT,),
        related=("mechanical/M-7104", "mechanical/M-7206", "mechanical/M-7208"),
        formula=_formula,
    )
)
