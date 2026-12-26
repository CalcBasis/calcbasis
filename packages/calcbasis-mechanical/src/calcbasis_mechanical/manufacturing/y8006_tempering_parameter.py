"""mechanical/Y-8006 — tempering parameter and equivalent tempering."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_TEMPER, need, scope_error

CALC_ID = "mechanical/Y-8006"


def _formula(v, ctx):
    constant = v["constant"]

    def hours(parameter: float, celsius: float) -> float:
        power = parameter / (celsius + 273.15) - constant
        if abs(power) > 12.0:
            raise scope_error(CALC_ID, "the equivalent time is beyond any real one.", "Choose closer temperatures.")
        return 10.0**power

    def level(celsius: float, time: float) -> float:
        value = (celsius + 273.15) * (constant + math.log10(time))
        if value <= 0.0:
            raise scope_error(CALC_ID, "the time is too short for this constant.", "Check the unit of the time.")
        return value

    total = v["time"]
    parameter = level(v["temperature"], total)
    second = [n for n in ("second_temperature", "second_time") if v[n] is not None]
    if second:
        need(CALC_ID, v, ("second_temperature", "second_time"), "a second tempering")
        total += hours(level(v["second_temperature"], v["second_time"]), v["temperature"])
        parameter = level(v["temperature"], total)
    out = {"parameter": parameter, "total_time": total}
    if v["new_temperature"] is not None:
        out["equivalent_time"] = hours(parameter, v["new_temperature"])
    if v["new_time"] is not None:
        level(v["temperature"], v["new_time"])
        out["equivalent_temperature"] = parameter / (constant + math.log10(v["new_time"])) - 273.15
    if any(v[n] is not None and v[n] > 720.0 for n in ("temperature", "second_temperature", "new_temperature")):
        ctx.warn(
            "near_transformation", "Above about 720 °C steel starts to form austenite; the parameter does not hold."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tempering parameter and equivalent tempering",
        version="1.0.0",
        summary="Hollomon-Jaffe parameter of a tempering or stress relief, the time that gives the same effect at another temperature and the temperature for another time, also for two steps.",
        keywords=(
            "Hollomon-Jaffe",
            "tempering parameter",
            "equivalent tempering",
            "Larson-Miller",
            "stress relief",
            "回火参数",
            "等效回火",
            "回火时间",
            "回火温度",
        ),
        inputs=(
            Param(
                "temperature",
                "Tempering temperature.",
                unit="degC",
                symbol="T_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "time", "Time at this temperature.", unit="hour", symbol="t_1", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "constant",
                "Constant of the steel, for times in hours.",
                symbol="C_t",
                required=False,
                default=14.3,
                default_reason="value of the cited lecture; use the one of your master curve",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_temperature",
                "Temperature of a second tempering of the same part.",
                unit="degC",
                symbol="T_2",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "second_time",
                "Time of the second tempering.",
                unit="hour",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "new_temperature",
                "Other temperature, to get the time.",
                unit="degC",
                symbol="T_n",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "new_time",
                "Other time, to get the temperature.",
                unit="hour",
                symbol="t_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("parameter", "Tempering parameter with kelvin and hours.", "1", "P_t"),
            Output("total_time", "Time at the first temperature that equals both steps.", "hour", "t_e"),
            Output("equivalent_time", "Time at the new temperature.", "hour", "t_q"),
            Output("equivalent_temperature", "Temperature for the new time.", "degC", "T_q"),
        ),
        formulas=(
            "P_t = T·(C_t + log₁₀ t), T in kelvin, t in hours",
            "t_q = 10^(P_t/T_n − C_t)",
            "T_q = P_t/(C_t + log₁₀ t_n)",
            "t_e = t_1 + 10^(T_2·(C_t + log₁₀ t_2)/T_1 − C_t)",
        ),
        assumptions=(
            "The hardness depends on time and temperature only through the parameter.",
            "Heating and cooling times are not counted.",
        ),
        limitations=(
            "The hardness itself needs the master curve of the steel.",
            "The constant changes with the steel; many published curves use other values, and curve and constant belong together.",
            "Not across a secondary hardening peak or into temper embrittlement.",
        ),
        sources=(NPTEL_TEMPER,),
        related=(
            "mechanical/Y-8001",
            "mechanical/Y-7306",
            "mechanical/M-1102",
        ),
        formula=_formula,
    )
)
