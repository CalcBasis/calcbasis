"""mechanical/U-8101 — time to maximum rate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import GAS_CONSTANT, ZERO, bisect, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-8101"


def _formula(v, ctx):
    base = v["reference_temperature"] + ZERO
    ratio = 1000.0 * v["activation_energy"] / GAS_CONSTANT

    def log_rate(kelvin):
        return math.log(v["heat_rate"]) + ratio * (1.0 / base - 1.0 / kelvin)

    def log_time(kelvin):
        """Logarithm of the time in hours."""
        return math.log(v["specific_heat"] * 1000.0 * kelvin**2 / ratio / 3600.0) - log_rate(kelvin)

    kelvin = base if v["temperature"] is None else v["temperature"] + ZERO
    if abs(log_time(kelvin)) > 200.0:
        raise scope_error(CALC_ID, "the temperature is too far from the reference.", "Give a closer heat_rate.")
    if ratio / kelvin < 10.0:
        ctx.warn("flat", "The activation energy is so low that the expansion is inexact.")
    rate = math.exp(log_rate(kelvin))
    out = {
        "time": math.exp(log_time(kelvin)),
        "heat_rate_result": rate,
        "start_rise": 3.6 * rate / v["specific_heat"],
    }
    # The time falls with the temperature up to E_a/(2·R).
    wanted, top = math.log(v["wanted_time"]), ratio / 2.0
    if log_time(top) < wanted < log_time(10.0):
        limit = bisect(lambda x: wanted - log_time(x), 10.0, top)
        out["limit_temperature"] = limit - ZERO
        out["limit_heat_rate"] = math.exp(log_rate(limit))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Time to maximum rate under adiabatic conditions (TMRad) and TD24",
        version="1.0.0",
        summary=(
            "Adiabatic time to the maximum rate of a decomposition from its heat release at one temperature and "
            "its activation energy, and the temperature at which this time is 24 hours or another wanted time."
        ),
        keywords=(
            "TMRad",
            "time to maximum rate",
            "TD24",
            "adiabatic induction time",
            "thermal runaway decomposition",
            "heat release rate",
            "最大反应速率到达时间",
            "分解反应",
            "热失控",
            "绝热诱导期",
            "致爆时间",
        ),
        inputs=(
            positive("heat_rate", "Heat released per mass at the reference temperature.", "W/kg", "q_0"),
            temperature("reference_temperature", "Temperature of the heat release.", "t_0"),
            positive("activation_energy", "Activation energy of the decomposition.", "kJ/mol", "E_a"),
            positive("specific_heat", "Specific heat capacity of the mixture.", "kJ/(kg*K)", "c_p"),
            temperature(
                "temperature",
                "Temperature at which the content is left without cooling.",
                "t",
                required=False,
                default_reason="the reference temperature",
            ),
            positive(
                "wanted_time",
                "Time for which the temperature is wanted.",
                "h",
                "θ_w",
                required=False,
                default=24.0,
                default_reason="the usual limit in safety assessments",
            ),
        ),
        outputs=(
            Output("time", "Time to the maximum rate.", "h", "θ_m"),
            Output("heat_rate_result", "Heat release at the temperature.", "W/kg", "q"),
            Output("start_rise", "Rise of the temperature at the start.", "delta_degC/h", "w_0"),
            Output("limit_temperature", "Temperature with the wanted time.", "degC", "t_w"),
            Output("limit_heat_rate", "Heat release at this temperature.", "W/kg", "q_w"),
        ),
        formulas=(
            "q(T) = q_0·exp[(E_a/R)·(1/T_0 − 1/T)]",
            "θ_m = c_p·R·T²/(q·E_a), w_0 = q/c_p",
            "θ_m(t_w) = θ_w",
        ),
        assumptions=(
            (
                "Zero order: the reactant is not used up before the maximum, which is on the safe side for most "
                "decompositions."
            ),
            (
                "The exponent of the Arrhenius equation is expanded at the start temperature. This is good for "
                "E_a/(R·T) above about 20."
            ),
            "No heat is lost, as in a large vessel.",
        ),
        limitations=(
            (
                "Not for autocatalytic decompositions, whose rate depends on the history; there the real time can be "
                "shorter."
            ),
            (
                "Heat releases measured far above the wanted temperature carry the error of the activation energy "
                "with them."
            ),
            (
                "Use measured heats and rates from calorimetry. A safety assessment needs a specialist and the local "
                "rules."
            ),
        ),
        sources=(
            own(
                "Self-heating by a reaction of zero order without heat loss",
                "c_p·dT/dθ = q(T), integrated with the exponent expanded at the start temperature. The time to infinite rate is c_p·R·T²/(q·E_a).",
            ),
        ),
        related=(
            "mechanical/U-8002",
            "mechanical/U-8107",
            "mechanical/U-2001",
        ),
        formula=_formula,
    )
)
