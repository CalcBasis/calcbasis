"""mechanical/U-8107 — time to react after loss of cooling."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import GAS_CONSTANT, ZERO, bisect, missing, nonnegative, own, positive, scope_error, temperature
from ._thermal import gauss

CALC_ID = "mechanical/U-8107"


def _formula(v, ctx):
    base = v["reference_temperature"] + ZERO
    start = base if v["start_temperature"] is None else v["start_temperature"] + ZERO
    limit = v["limit_temperature"] + ZERO
    if limit <= start:
        raise scope_error(CALC_ID, "the limit is not above the start.", "Check limit_temperature.")
    if v["remaining_cooling"] > 0.0 and v["coolant_temperature"] is None:
        raise missing(CALC_ID, "the remaining cooling needs its temperature.", "Give coolant_temperature.")
    ratio = 1000.0 * v["activation_energy"] / GAS_CONSTANT
    if ratio * abs(1.0 / base - 1.0 / limit) > 200.0 or ratio * abs(1.0 / base - 1.0 / start) > 200.0:
        raise scope_error(CALC_ID, "the temperatures are too far from the reference.", "Give a closer heat_rate.")
    sink = (v["coolant_temperature"] or 0.0) + ZERO
    capacity = v["mass"] * v["specific_heat"] + v["vessel_heat"]

    def net(kelvin):
        """Heat that stays in the content, in kW."""
        heat = v["mass"] * v["heat_rate"] * math.exp(ratio * (1.0 / base - 1.0 / kelvin))
        return heat / 1000.0 + v["extra_power"] - v["remaining_cooling"] * (kelvin - sink) / 1000.0

    first = net(start)
    out = {"start_rise": 60.0 * first / capacity, "start_heat": first}
    if first <= 0.0:
        ctx.warn("holds", "The remaining cooling takes away all the heat: the content does not warm up.")
        return out
    # Along the way the net heat is lowest where its slope changes sign; the slope only rises below E_a/(2·R).
    steps = 2000
    width = (limit - start) / steps
    for i in range(1, steps + 1):
        if net(start + i * width) <= 0.0:
            low, high = start + (i - 1) * width, start + i * width
            out["steady_temperature"] = bisect(lambda x: -net(x), low, high) - ZERO
            ctx.warn("holds", "The remaining cooling stops the rise below the limit.")
            return out
    time = gauss(lambda x: 1.0 / net(x), start, limit, 800) * capacity / 60.0
    out.update(limit_rise=60.0 * net(limit) / capacity, time=time, time_linear=(limit - start) / out["start_rise"])
    if time < 10.0:
        ctx.warn("short", "Less than ten minutes are left to act.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Warming after loss of cooling and time left to act",
        version="1.0.0",
        summary=(
            "Rate of the temperature rise after loss of cooling or stirring and the time to a limit temperature, "
            "with a heat release that is constant or grows with the temperature, the heat capacity of the vessel "
            "and a remaining cooling."
        ),
        keywords=(
            "loss of cooling",
            "time to limit temperature",
            "self-heating rate",
            "grace period reactor",
            "cooling failure time",
            "stirrer failure",
            "断冷却",
            "停搅拌",
            "处置时间",
            "升温速率",
            "可用时间",
            "应急响应时间",
        ),
        inputs=(
            positive("heat_rate", "Heat released per mass at the reference temperature.", "W/kg", "q_0"),
            temperature("reference_temperature", "Temperature of the heat release.", "t_0"),
            nonnegative(
                "activation_energy",
                "Activation energy of the heat release; 0 for a constant release, such as by dosing.",
                "kJ/mol",
                "E_a",
                required=False,
                default=0.0,
                default_reason="constant heat release",
            ),
            positive("mass", "Mass of the content.", "kg", "m"),
            positive("specific_heat", "Specific heat capacity of the content.", "kJ/(kg*K)", "c_p"),
            nonnegative(
                "vessel_heat",
                "Heat capacity of the vessel parts that warm up too.",
                "kJ/K",
                "C_v",
                required=False,
                default=0.0,
                default_reason="left out, on the safe side",
            ),
            nonnegative(
                "extra_power",
                "Constant heat from other causes, such as stirring.",
                "kW",
                "P_s",
                required=False,
                default=0.0,
                default_reason="none",
            ),
            nonnegative(
                "remaining_cooling",
                "Remaining heat transfer: coefficient times area.",
                "W/K",
                "U_A",
                required=False,
                default=0.0,
                default_reason="none",
            ),
            temperature(
                "coolant_temperature",
                "Temperature on the other side, for the remaining cooling.",
                "t_c",
                required=False,
            ),
            temperature(
                "start_temperature",
                "Temperature at the failure.",
                "t_s",
                required=False,
                default_reason="the reference temperature",
            ),
            temperature("limit_temperature", "Temperature that must not be passed.", "t_l"),
        ),
        outputs=(
            Output("start_rise", "Rise of the temperature at the start.", "delta_degC/min", "w_0"),
            Output("limit_rise", "Rise of the temperature at the limit.", "delta_degC/min", "w_l"),
            Output("start_heat", "Net heat at the start.", "kW", "Q_0"),
            Output("time", "Time to the limit temperature.", "min", "θ_l"),
            Output(
                "steady_temperature",
                "Temperature at which the remaining cooling holds the content, if it is below the limit.",
                "degC",
                "t_e",
            ),
            Output("time_linear", "Time if the rise at the start went on.", "min", "θ_0"),
        ),
        formulas=(
            "q(T) = q_0·exp[(E_a/R)·(1/T_0 − 1/T)]",
            "Q(T) = m·q(T)/1000 + P_s − U_A·(t − t_c)/1000",
            "w = 60·Q/(m·c_p + C_v)",
            "θ_l = ∫dt/w from t_s to t_l",
        ),
        assumptions=("Content of one temperature, reactant not used up, no evaporation.",),
        limitations=(
            "Without stirring the content does not have one temperature: hot layers can be ahead of the mean.",
            (
                "Take the unreacted share into account: a heat release that ends early gives a lower end temperature, "
                "see U-8002."
            ),
            (
                "Use measured heats and rates from calorimetry. A safety assessment needs a specialist and the local "
                "rules."
            ),
        ),
        sources=(
            own(
                "Heat balance of a reactor after the loss of cooling",
                "Integrated numerically; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-8002",
            "mechanical/U-8101",
            "mechanical/U-8108",
            "mechanical/U-5009",
        ),
        formula=_formula,
    )
)
