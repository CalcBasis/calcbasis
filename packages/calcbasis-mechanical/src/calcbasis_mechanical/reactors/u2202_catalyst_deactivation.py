"""mechanical/U-2202 — activity of a catalyst over time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    CATALYSIS_CHAPTER,
    GAS_CONSTANT,
    ZERO,
    exp_or_zero,
    missing,
    nonnegative,
    positive,
    scope_error,
    temperature,
)
from ._thermal import gauss

CALC_ID = "mechanical/U-2202"


def _formula(v, ctx):
    kind = v["decay"]
    if kind == "coking":
        if v["coking_factor"] is None or v["coking_power"] is None:
            raise missing(CALC_ID, "coking needs its factor and power.", "Give coking_factor and coking_power.")
        factor, power = v["coking_factor"], v["coking_power"]

        def activity(t):
            return 1.0 / (1.0 + factor * t**power)

        def when(a):
            return ((1.0 / a - 1.0) / factor) ** (1.0 / power)
    else:
        if v["decay_constant"] is None:
            raise missing(CALC_ID, f"{kind} needs its decay constant.", "Give decay_constant.")
        speed = v["decay_constant"] * (v["poison"] if kind == "poisoning" else 1.0)
        m = 1.0 - (2.0 if kind == "sintering" else v["activity_order"])

        def activity(t):
            if m == 0.0:
                return exp_or_zero(-speed * t)
            left = 1.0 - m * speed * t
            return left ** (1.0 / m) if left > 0.0 else 0.0

        def when(a):
            return -math.log(a) / speed if m == 0.0 else (1.0 - a**m) / (m * speed)

    if v["time"] is None and v["activity"] is None:
        raise missing(CALC_ID, "nothing is asked for.", "Give time, activity or both.")
    out = {}
    now = v["activity"]
    if v["time"] is not None:
        now = activity(v["time"])
        out["activity_result"] = now
        end = v["time"]
        if end > 0.0:
            # The substitution t = end·w⁴ keeps the steep start of the coking law smooth.
            out["mean_activity"] = gauss(lambda w: 4.0 * w**3 * activity(end * w**4), 0.0, 1.0, 400)
        if now <= 0.0:
            ctx.warn("dead_catalyst", "The catalyst has lost all of its activity before this time.")
    if v["activity"] is not None:
        out["time_result"] = when(v["activity"])
    if (v["temperature"] is None) != (v["activation_energy"] is None):
        raise missing(CALC_ID, "the higher temperature needs two inputs.", "Give temperature and activation_energy.")
    if v["temperature"] is not None and now > 0.0:
        inverse = 1.0 / (v["temperature"] + ZERO) + GAS_CONSTANT / (1000.0 * v["activation_energy"]) * math.log(now)
        if inverse <= 1.0 / 5000.0:
            raise scope_error(CALC_ID, "no temperature makes up for this loss.", "Ask for a higher activity.")
        out["temperature_needed"] = 1.0 / inverse - ZERO
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Catalyst deactivation: activity over the time on stream",
        version="1.0.0",
        summary=(
            "Activity of a catalyst after a time on stream by sintering, coking or poisoning, the time until a "
            "given activity is left, the mean activity, and the temperature that makes up for the loss."
        ),
        keywords=(
            "catalyst deactivation",
            "sintering",
            "coking",
            "catalyst poisoning",
            "catalyst activity decay",
            "catalyst life",
            "temperature-time trajectory",
            "催化剂失活",
            "烧结",
            "结焦",
            "中毒",
            "催化剂寿命",
            "活性衰减",
        ),
        inputs=(
            Param(
                "decay",
                "sintering: second order in the activity. coking: power of the time. poisoning: with the concentration of the poison and any order in the activity.",
                kind="choice",
                choices=("sintering", "coking", "poisoning"),
            ),
            positive(
                "decay_constant",
                "Decay constant, for sintering and poisoning; for poisoning per mol/L of the poison if its concentration is given.",
                "1/h",
                "k_d",
                required=False,
            ),
            positive(
                "poison",
                "Concentration of the poison in mol/L, for poisoning.",
                "mol/L",
                "C_p",
                required=False,
                default=1.0,
                default_reason="contained in the decay constant",
            ),
            Param(
                "activity_order",
                "Order in the activity, for poisoning.",
                unit="1",
                symbol="m_d",
                hard_min=0.0,
                hard_max=4.0,
                required=False,
                default=1.0,
                default_reason="usual for poisoning",
            ),
            positive(
                "coking_factor", "Factor B of a = 1/(1 + B·t^n) with t in h, for coking.", "1", "B_c", required=False
            ),
            positive("coking_power", "Power n of the time, for coking.", "1", "n_c", required=False),
            nonnegative("time", "Time on stream.", "h", "t", required=False),
            Param(
                "activity",
                "Activity for which the time is wanted.",
                unit="1",
                symbol="a_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            temperature(
                "temperature",
                "Temperature with fresh catalyst, for the temperature that makes up for the loss.",
                "t_0",
                required=False,
            ),
            positive(
                "activation_energy",
                "Activation energy of the main reaction, for that temperature.",
                "kJ/mol",
                "E_a",
                required=False,
            ),
        ),
        outputs=(
            Output("activity_result", "Activity after the time: rate over the rate of fresh catalyst.", "1", "a"),
            Output("time_result", "Time until the given activity is left.", "h", "t_a"),
            Output("mean_activity", "Mean activity over the time.", "1", "a_m"),
            Output(
                "temperature_needed",
                "Temperature at which the catalyst is as fast as when it was fresh.",
                "degC",
                "t_c",
            ),
        ),
        formulas=(
            "sintering: −da/dt = k_d·a², a = 1/(1 + k_d·t)",
            "coking: a = 1/(1 + B_c·t^n_c)",
            "poisoning: −da/dt = k_d·C_p·a^m_d",
            "1/T_c = 1/T_0 + (R/E_a)·ln a",
        ),
        assumptions=(
            "The decay does not depend on the conversion, and the temperature stays the same during the decay.",
        ),
        limitations=(
            (
                "The higher temperature that makes up for the loss also makes the decay faster; go in steps with new "
                "decay constants."
            ),
            "Decay constants come from long tests with the real feed; short tests give values that are too high.",
        ),
        sources=(CATALYSIS_CHAPTER,),
        related=(
            "mechanical/U-2001",
            "mechanical/U-2201",
            "mechanical/U-2005",
            "mechanical/U-3206",
        ),
        formula=_formula,
    )
)
