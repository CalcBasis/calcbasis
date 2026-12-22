"""mechanical/F-1107 — temperature window of an oil from the viscosity limits of a pump."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import KELVIN
from .f1103_viscosity_temperature import D341

REXROTH_LIMITS = Source(
    title="How to define a machine's optimum operating viscosity range",
    publisher="Machinery Lubrication (Noria)",
    license_status="method_cited",
    url="https://machinerylubrication.com/Articles/Print/23915?id=23915",
    note="Read for the limits of an axial piston pump Bosch Rexroth A10VO140: at most 1000 mm²/s at a cold start, 16 to "
    "36 mm²/s as the best range and at least 10 mm²/s.",
)
OFFSET = 0.7

CALC_ID = "mechanical/F-1107"


def _loglog(viscosity: float) -> float:
    return math.log10(math.log10(viscosity + OFFSET))


def _formula(v, ctx):
    x1, x2 = (math.log10(v[k] + KELVIN) for k in ("temperature_1", "temperature_2"))
    y1, y2 = _loglog(v["viscosity_1"]), _loglog(v["viscosity_2"])
    if x1 == x2 or (y1 - y2) * (x2 - x1) <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the two points do not show a viscosity that falls with the temperature. No result is returned.",
            hint="Give two different temperatures; the warmer one must have the smaller viscosity.",
        )
    limits = [v[k] for k in ("start_viscosity", "best_viscosity_high", "best_viscosity_low", "least_viscosity")]
    if not (limits[0] >= limits[1] > limits[2] >= limits[3]):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the viscosity limits must fall from the cold start over the best range to the least one.",
            hint="Order: start_viscosity ≥ best_viscosity_high > best_viscosity_low ≥ least_viscosity.",
        )
    slope = (y1 - y2) / (x2 - x1)
    start, low, high, hot = (10.0 ** (x1 + (y1 - _loglog(n)) / slope) - KELVIN for n in limits)

    def viscosity(temperature: float) -> float:
        return 10.0 ** (10.0 ** (y1 - slope * (math.log10(temperature + KELVIN) - x1))) - OFFSET

    out = {
        "lowest_start_temperature": start,
        "best_temperature_low": low,
        "best_temperature_high": high,
        "highest_temperature": hot,
    }
    cold, working = v["coldest_temperature"], v["working_temperature"]
    if cold is not None:
        out["viscosity_at_start"] = viscosity(cold)
        if cold < start:
            ctx.warn(
                "too_thick_to_start", f"At {cold:g} °C the oil is thicker than the pump may start with: warm it up."
            )
    if working is not None:
        out["viscosity_at_work"] = viscosity(working)
        if working > hot:
            ctx.warn(
                "too_thin", f"At {working:g} °C the oil is thinner than the pump stands: cool it or take a thicker one."
            )
        elif not low <= working <= high:
            ctx.warn("outside_best_range", f"At {working:g} °C the viscosity lies outside the best range of the pump.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature window of a hydraulic oil from the viscosity limits of the pump",
        version="1.0.0",
        summary=(
            "Lowest starting temperature, best temperature range and highest temperature of a hydraulic oil from "
            "its viscosity at two temperatures and the viscosity limits the maker of the pump gives, with a check "
            "of your coldest start and your working temperature."
        ),
        keywords=(
            "oil temperature window",
            "viscosity limits hydraulic pump",
            "cold start viscosity limit",
            "optimum viscosity range 16 to 36",
            "lowest starting temperature hydraulic oil",
            "between which temperatures can a pump run",
            "which oil for the temperature range",
            "工作粘度 校核",
            "冷启动 最大粘度",
            "最佳粘度范围",
            "液压油 允许温度范围",
            "选油 环境温度",
        ),
        inputs=(
            Param(
                "viscosity_1",
                "Kinematic viscosity at the first temperature, usually 40 °C.",
                unit="mm**2/s",
                symbol="ν_1",
                hard_min=0.5,
                soft_min=2.0,
                range_reason="below about 2 mm²/s the equation needs a further term that is left out here",
            ),
            Param(
                "temperature_1",
                "First temperature.",
                unit="degC",
                symbol="T_1",
                hard_min=-60.0,
                hard_max=300.0,
                required=False,
                default=40.0,
                default_reason="data sheets give 40 °C",
            ),
            Param(
                "viscosity_2",
                "Kinematic viscosity at the second temperature, usually 100 °C.",
                unit="mm**2/s",
                symbol="ν_2",
                hard_min=0.5,
                soft_min=2.0,
                range_reason="below about 2 mm²/s the equation needs a further term that is left out here",
            ),
            Param(
                "temperature_2",
                "Second temperature.",
                unit="degC",
                symbol="T_2",
                hard_min=-60.0,
                hard_max=300.0,
                required=False,
                default=100.0,
                default_reason="data sheets give 100 °C",
            ),
            Param(
                "start_viscosity",
                "Largest viscosity the pump may start with.",
                unit="mm**2/s",
                symbol="ν_s",
                required=False,
                default=1000.0,
                default_reason="axial piston pump Rexroth A10VO",
                hard_min=2.0,
            ),
            Param(
                "best_viscosity_high",
                "Upper end of the best range.",
                unit="mm**2/s",
                symbol="ν_a",
                required=False,
                default=36.0,
                default_reason="axial piston pump Rexroth A10VO",
                hard_min=2.0,
            ),
            Param(
                "best_viscosity_low",
                "Lower end of the best range.",
                unit="mm**2/s",
                symbol="ν_b",
                required=False,
                default=16.0,
                default_reason="axial piston pump Rexroth A10VO",
                hard_min=2.0,
            ),
            Param(
                "least_viscosity",
                "Smallest viscosity the pump stands.",
                unit="mm**2/s",
                symbol="ν_h",
                required=False,
                default=10.0,
                default_reason="axial piston pump Rexroth A10VO",
                hard_min=2.0,
            ),
            Param(
                "coldest_temperature",
                "Temperature of the oil at the coldest start.",
                unit="degC",
                symbol="T_c",
                hard_min=-60.0,
                hard_max=300.0,
                required=False,
            ),
            Param(
                "working_temperature",
                "Temperature of the oil at work.",
                unit="degC",
                symbol="T_w",
                hard_min=-60.0,
                hard_max=300.0,
                required=False,
            ),
        ),
        outputs=(
            Output("lowest_start_temperature", "Lowest temperature at which the pump may start.", "degC", "T_s"),
            Output("best_temperature_low", "Lower end of the best temperature range.", "degC", "T_a"),
            Output("best_temperature_high", "Upper end of the best temperature range.", "degC", "T_b"),
            Output("highest_temperature", "Highest temperature the pump stands with this oil.", "degC", "T_h"),
            Output("viscosity_at_start", "Viscosity at the coldest start.", "mm**2/s", "ν_c"),
            Output("viscosity_at_work", "Viscosity at the working temperature.", "mm**2/s", "ν_w"),
        ),
        formulas=(
            "W(ν) = lg lg(ν + 0.7)",
            "B = [W(ν_1) − W(ν_2)]/(lg T_2 − lg T_1), T in K",
            "lg T(ν) = lg T_1 + [W(ν_1) − W(ν)]/B",
            "T_s = T(ν_s), T_a = T(ν_a), T_b = T(ν_b), T_h = T(ν_h)",
            "W(ν_c) = W(ν_1) − B·(lg T_c − lg T_1), the same for ν_w",
        ),
        assumptions=(("The oil follows the Walther equation between and beyond the two points."),),
        limitations=(
            ("Take the limits from the data sheet of your own pump; the defaults are those of one axial piston pump."),
            (
                "Near the pour point oil is thicker than the equation says, and oil with viscosity improvers is "
                "thinner in narrow gaps."
            ),
            ("The seals and the oil itself set a limit of their own to the highest temperature."),
        ),
        sources=(
            REXROTH_LIMITS,
            D341,
        ),
        related=(
            "mechanical/F-1103",
            "mechanical/F-1102",
            "mechanical/F-7207",
            "mechanical/F-5006",
        ),
        formula=_formula,
    )
)
