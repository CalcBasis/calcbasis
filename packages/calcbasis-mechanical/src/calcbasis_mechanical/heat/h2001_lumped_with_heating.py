"""mechanical/H-2001 — body of even temperature with a constant heat input."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._transient import LUMPED

CALC_ID = "mechanical/H-2001"


def _formula(v, ctx):
    if v["time"] is None and v["target_temperature"] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: give time or target_temperature.", hint="Both may be given together."
        )
    capacity, loss, power = v["mass"] * v["specific_heat"], v["heat_loss_coefficient"], v["heat_input"]
    start, around = v["initial_temperature"], v["fluid_temperature"]
    first = power - loss * (start - around)
    out = {"initial_rate": first}
    if loss > 0.0:
        constant, final = capacity / loss, around + power / loss
        if final < -273.15:
            raise scope_error(CALC_ID, "the steady state lies below absolute zero.", "Reduce the cooling.")
        out["time_constant"], out["steady_temperature"] = constant, final
    if v["time"] is not None:
        if loss > 0.0:
            t = final + (start - final) * math.exp(-v["time"] / constant)
        else:
            t = start + power * v["time"] / capacity
            if t < -273.15:
                raise scope_error(CALC_ID, "the body would fall below absolute zero.", "Take a shorter time.")
        out["temperature"], out["loss"] = t, loss * (t - around)
        out["stored_power"] = power - out["loss"]
    if v["target_temperature"] is not None:
        target = v["target_temperature"]
        reached = first * (target - start) > 0.0 and (loss == 0.0 or (final - target) * (target - start) > 0.0)
        if target != start and not reached:
            raise scope_error(
                CALC_ID, "the target is never reached.", "It must lie between the first and the steady temperature."
            )
        if target == start:
            out["time_to_target"] = 0.0
        elif loss > 0.0:
            out["time_to_target"] = constant * math.log((start - final) / (target - final))
        else:
            out["time_to_target"] = (target - start) * capacity / power
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Body with a heater: temperature over time and steady temperature",
        version="1.0.0",
        summary=(
            "Temperature after a time, or the time to a temperature, of a part, vessel or block with a constant "
            "heat input that loses heat to its surroundings, with its steady temperature and time constant: "
            "heaters, motors, electronics, stirred tanks."
        ),
        keywords=(
            "lumped capacitance with heat generation",
            "heater warm up time",
            "heat up time with heat loss",
            "temperature rise time constant",
            "motor warm up curve",
            "集总参数法 内热源",
            "加热器升温时间",
            "恒定功率升温",
            "温升曲线",
            "热时间常数",
        ),
        inputs=(
            positive("mass", "Mass of the body.", "kg", "m"),
            positive("specific_heat", "Specific heat of the body.", "J/(kg*K)", "c"),
            Param("heat_input", "Constant heat put into the body; negative for cooling.", unit="W", symbol="P"),
            temperature("initial_temperature", "Temperature at the start.", "t_i"),
            temperature("fluid_temperature", "Temperature of the surroundings.", "t_f"),
            Param(
                "heat_loss_coefficient",
                "Heat loss per kelvin above the surroundings, coefficient times area. 0 for a perfectly insulated body.",
                unit="W/K",
                symbol="G",
                hard_min=0.0,
            ),
            Param("time", "Time since the start.", unit="s", symbol="τ", required=False, hard_min=0.0),
            temperature("target_temperature", "Temperature whose time is wanted.", "t_t", required=False),
        ),
        outputs=(
            Output("steady_temperature", "Temperature after a very long time.", "degC", "t_e"),
            Output("time_constant", "Time constant.", "s", "τ_c"),
            Output("temperature", "Temperature after the time.", "degC", "t"),
            Output("time_to_target", "Time to the target temperature.", "s", "τ_t"),
            Output("initial_rate", "Heat that goes into the body at the start.", "W", "Q_0"),
            Output("stored_power", "Heat that still goes into the body after the time.", "W", "Q_s"),
            Output("loss", "Heat given to the surroundings after the time.", "W", "Q_l"),
        ),
        formulas=(
            "τ_c = m·c/G, t_e = t_f + P/G",
            "t = t_e + (t_i − t_e)·exp(−τ/τ_c); for G = 0: t = t_i + P·τ/(m·c)",
            "τ_t = τ_c·ln((t_i − t_e)/(t_t − t_e)); for G = 0: τ_t = (t_t − t_i)·m·c/P",
            "Q_0 = P − G·(t_i − t_f)",
            "Q_l = G·(t − t_f), Q_s = P − Q_l",
        ),
        assumptions=(
            "The body has one temperature inside: h·V/(A·k) is below about 0.1.",
            "Heat input, coefficient and specific heat stay the same.",
        ),
        limitations=(
            "Without heat input mechanical/V-9018 gives the same with the Biot number.",
            "For radiation at high temperature use mechanical/H-2002.",
        ),
        sources=(LUMPED,),
        related=(
            "mechanical/V-9018",
            "mechanical/H-2002",
            "mechanical/H-2003",
        ),
        formula=_formula,
    )
)
