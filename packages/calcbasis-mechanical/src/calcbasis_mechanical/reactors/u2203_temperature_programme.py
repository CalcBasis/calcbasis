"""mechanical/U-2203 — raising the temperature to make up for decay."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    CATALYSIS_CHAPTER,
    GAS_CONSTANT,
    ZERO,
    exp_or_zero,
    nonnegative,
    one_of,
    own,
    positive,
    scope_error,
    temperature,
)

CALC_ID = "mechanical/U-2203"


def _formula(v, ctx):
    t0, k = v["start_temperature"] + ZERO, v["decay_constant"]
    main = 1000.0 * v["activation_energy"] / GAS_CONSTANT
    c = main * (1.0 - v["activity_order"]) + 1000.0 * v["decay_energy"] / GAS_CONSTANT
    if one_of(CALC_ID, v, ("temperature", "time")) == "temperature":
        t = v["temperature"] + ZERO
        if t <= t0:
            raise CalcError("invalid_value", f"{CALC_ID}: temperature must lie above the start.", hint="Check it.")
        y = 1.0 / t0 - 1.0 / t
        if -c * y > 690.0:
            raise scope_error(CALC_ID, "the time leaves the range of numbers.", "Check the energies.")
        time = main / k * (y if abs(c * y) < 1e-12 else -math.expm1(-c * y) / c)
    else:
        time = v["time"]
        z = k * time / main
        if c * z >= 1.0:
            raise scope_error(CALC_ID, "the catalyst is dead before this time.", "Give a shorter time.")
        y = z if abs(c * z) < 1e-12 else -math.log1p(-c * z) / c
        if 1.0 / t0 - y <= 1.0 / 5000.0:
            raise scope_error(CALC_ID, "no real temperature makes up for this decay.", "Give a shorter time.")
        t = 1.0 / (1.0 / t0 - y)
    return {
        "time_result": time,
        "temperature_result": t - ZERO,
        "activity": exp_or_zero(-main * y),
        "rise_rate_start": 24.0 * k * t0**2 / main,
        "rise_rate_end": 24.0 * k * t**2 / main * math.exp(min(c * y, 690.0)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Raising the temperature to make up for catalyst decay",
        version="1.0.0",
        summary=(
            "Time after which a reactor must run at a given higher temperature to keep its conversion while the "
            "catalyst loses activity, or the temperature after a time, and the length of the run up to the "
            "highest temperature."
        ),
        keywords=(
            "temperature-time trajectory",
            "catalyst decay compensation",
            "end of run temperature",
            "start of run temperature",
            "deactivation temperature ramp",
            "升温补偿失活",
            "催化剂提温",
            "运行末期温度",
            "温度时间曲线",
            "提温曲线",
        ),
        inputs=(
            temperature("start_temperature", "Temperature at the start of the run with fresh catalyst.", "t_0"),
            positive("decay_constant", "Decay constant at the start temperature.", "1/h", "k_d0"),
            positive("activation_energy", "Activation energy of the main reaction.", "kJ/mol", "E_a"),
            nonnegative("decay_energy", "Activation energy of the decay.", "kJ/mol", "E_d"),
            Param(
                "activity_order",
                "Order of the decay in the activity.",
                unit="1",
                symbol="m_d",
                hard_min=0.0,
                hard_max=4.0,
                required=False,
                default=1.0,
                default_reason="first order",
            ),
            temperature(
                "temperature",
                "Higher temperature, for example the highest allowed. Give this or the time.",
                "t_1",
                required=False,
            ),
            positive("time", "Time on stream.", "h", "θ", required=False),
        ),
        outputs=(
            Output("time_result", "Time on stream at which the temperature is needed.", "h", "t_r"),
            Output("temperature_result", "Temperature then.", "degC", "t_n"),
            Output("activity", "Activity then, over that of fresh catalyst.", "1", "a"),
            Output("rise_rate_start", "Rise of the temperature at the start.", "delta_degC/day", "s_0"),
            Output("rise_rate_end", "Rise of the temperature then.", "delta_degC/day", "s_1"),
        ),
        formulas=(
            "a = exp[−(E_a/R)·y], y = 1/T_0 − 1/T",
            "t_r = (E_a/R)·[1 − exp(−c·y)]/(k_d0·c), c = [E_a·(1 − m_d) + E_d]/R",
            "dT/dt = k_d0·T²·(R/E_a)·exp(c·y)",
        ),
        assumptions=(
            "Feed and conversion stay the same, so rate constant times activity is constant.",
            "One reaction and one decay law, both with the Arrhenius equation; one temperature in the reactor.",
        ),
        limitations=(
            "Side reactions grow with the temperature: the selectivity falls during the run.",
            (
                "The decay speeds up as the temperature rises. The highest temperature that catalyst, tubes and "
                "product allow ends the run."
            ),
            "Poisoning whose rate depends on the poison in the feed is not covered.",
        ),
        sources=(
            CATALYSIS_CHAPTER,
            own(
                "Temperature programme in closed form",
                "The condition of a constant rate put into the decay law and integrated.",
            ),
        ),
        related=(
            "mechanical/U-2202",
            "mechanical/U-2204",
            "mechanical/U-2001",
        ),
        formula=_formula,
    )
)
