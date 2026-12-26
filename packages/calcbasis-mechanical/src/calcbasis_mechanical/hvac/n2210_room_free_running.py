"""mechanical/N-2210 — free swing of the room temperature."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-2210"


def _formula(v, ctx):
    ua, cap = v["conductance"], v["capacity"]
    constant = cap / (3.6 * ua)
    steady = v["outdoor_temperature"] + v["gains"] / ua
    start = v["start_temperature"]
    out = {
        "time_constant": constant,
        "steady_temperature": steady,
        "rate": (steady - start) / constant,
        "half_time": constant * math.log(2.0),
        "gain_lift": v["gains"] / ua,
    }
    if v["time"] is not None:
        out["temperature"] = steady + (start - steady) * math.exp(-v["time"] / constant)
    if v["target_temperature"] is not None:
        target = v["target_temperature"]
        if abs(start - steady) < 1e-12:
            raise scope_error(CALC_ID, "the room already stands at its steady temperature.", "It never moves.")
        share_left = (target - steady) / (start - steady)
        if share_left <= 0.0:
            raise scope_error(CALC_ID, "the target lies beyond the steady temperature.", "The room never reaches it.")
        if share_left >= 1.0:
            raise scope_error(CALC_ID, "the target lies behind the start.", "The room moves the other way.")
        out["time_to_target"] = -constant * math.log(share_left)
        if out["time_to_target"] > 72.0:
            ctx.warn(
                "slow", "The room needs more than three days. Over so long a time the outdoor air does not stay steady."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Free swing of the room temperature: one node with a heat capacity",
        version="1.0.0",
        summary=(
            "How the temperature of a room moves when the plant is off: its time constant, the steady temperature "
            "it heads for, where it stands after a time and how long it takes to reach a temperature, for a room "
            "taken as one heat capacity."
        ),
        keywords=(
            "lumped capacity room model",
            "time constant of a room",
            "free running temperature",
            "room cooling down",
            "night setback warm up",
            "single node thermal model",
            "室温自然波动",
            "集总热容",
            "时间常数",
            "自由运行温度",
            "停机后降温",
            "升温时间",
        ),
        inputs=(
            Param(
                "conductance",
                "Heat loss coefficient of the room: the heat it loses per kelvin, through the envelope and with the air.",
                unit="W/K",
                symbol="UA",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "capacity",
                "Effective heat capacity of the room: the air, the furniture and the layers of the structure that follow a daily swing.",
                unit="kJ/K",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_temperature",
                "Temperature in the room at the start.",
                unit="degC",
                symbol="t_0",
                hard_min=-30.0,
                hard_max=60.0,
            ),
            Param(
                "outdoor_temperature",
                "Temperature outdoors, taken as steady.",
                unit="degC",
                symbol="t_o",
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param(
                "gains",
                "Heat that still reaches the room while the plant is off: the sun, people, lights and machines. Negative for a room that is still being cooled.",
                unit="W",
                symbol="Q",
                hard_min=0.0,
                default=0.0,
                default_reason="the room is left alone",
            ),
            Param(
                "time",
                "Time since the start, for the temperature then.",
                unit="h",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "target_temperature",
                "Temperature to reach, for the time it takes.",
                unit="degC",
                symbol="t_x",
                hard_min=-30.0,
                hard_max=60.0,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "time_constant", "Time constant of the room: the time in which it covers 63 % of the way.", "h", "t_c"
            ),
            Output("steady_temperature", "Temperature the room heads for, when it is left long enough.", "degC", "t_∞"),
            Output("temperature", "Temperature at the given time.", "degC", "t_τ"),
            Output("time_to_target", "Time it takes to reach the target temperature.", "h", "τ_x"),
            Output("rate", "Rate at which the temperature moves at the start.", "K/h", "dt"),
            Output("half_time", "Time in which half of the way is covered.", "h", "t_50"),
            Output(
                "gain_lift",
                "How far the heat left in the room lifts the steady temperature over the outdoor air.",
                "delta_degC",
                "Δt_Q",
            ),
        ),
        formulas=(
            "t_c = C/(3.6·UA), with C in kJ/K and UA in W/K",
            "t_∞ = t_o + Q/UA",
            "t(τ) = t_∞ + (t_0 − t_∞)·exp(−τ/t_c)",
            "τ_x = t_c·ln[(t_0 − t_∞)/(t_x − t_∞)]",
            "dt = (t_∞ − t_0)/t_c, t_50 = t_c·ln 2",
        ),
        assumptions=(
            (
                "The room is one node: one temperature, one heat capacity, one loss coefficient. The structure has no "
                "delay of its own."
            ),
            ("The outdoor temperature and the heat left in the room do not change over the time that is looked at."),
            "No moisture and no change of state are in the balance.",
        ),
        limitations=(
            (
                "One node is a rough picture of a heavy building. A thick wall answers with a delay of hours that "
                "this model cannot show; for that use mechanical/H-7405 or mechanical/H-7007."
            ),
            (
                "The effective heat capacity is not the whole mass of the building. Only the layers near the surface "
                "take part in a daily swing, usually the first 50 to 100 mm."
            ),
            (
                "The target is only reached when it lies between the start and the steady temperature. Otherwise the "
                "calculation is refused."
            ),
        ),
        sources=(
            own(
                "Lumped heat capacity of a room",
                "The usual first order balance C·dt/dτ = Q − UA·(t − t_o), solved for a steady outdoor temperature and a steady gain. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-1001",
            "mechanical/N-1007",
            "mechanical/H-7007",
            "mechanical/H-7405",
            "mechanical/N-2109",
        ),
        formula=_formula,
    )
)
