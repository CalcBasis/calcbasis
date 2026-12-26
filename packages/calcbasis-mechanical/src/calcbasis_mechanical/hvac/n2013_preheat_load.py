"""mechanical/N-2013 — preheating of a building that is heated now and then."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-2013"


def _formula(v, ctx):
    loss, capacity = v["loss_coefficient"], v["capacity"] * 1000.0
    constant = capacity / loss / 3600.0
    design, setback, outdoor = v["design_temperature"], v["setback_temperature"], v["outdoor_temperature"]
    if design <= setback:
        raise CalcError(
            "out_of_scope",
            "The room is already at or above the design temperature.",
            hint="Give a setback temperature below the design temperature of the room.",
        )
    if setback < outdoor:
        raise CalcError(
            "out_of_scope",
            "The room has fallen below the temperature outdoors, which this model cannot reach.",
            hint="Give a setback temperature at or above the temperature outdoors.",
        )
    steady = loss * (design - outdoor)
    power, time = v["power"], v["time"]
    if power is None and time is None:
        raise CalcError(
            "missing_input",
            "Give the power of the plant, or the time the preheating may take.",
            hint="With the power you get the time it takes; with the time you get the power it needs.",
        )
    out = {"steady_load": steady, "time_constant": constant}
    if power is not None:
        lift = power / loss
        if lift <= design - outdoor:
            raise CalcError(
                "out_of_scope",
                f"This power only holds the room at {outdoor + lift:.1f} °C, so it never reaches the design temperature.",
                hint="Give a power over the steady load, which is the loss coefficient times the difference between the room and outdoors.",
            )
        out["steady_temperature"] = outdoor + lift
        found = constant * math.log((lift + outdoor - setback) / (lift + outdoor - design))
        out["preheat_time"] = found
        out["preheat_factor"] = power / steady
        out["preheat_energy"] = power * found / 1000.0
        if time is not None:
            out["final_temperature"] = outdoor + lift + (setback - outdoor - lift) * math.exp(-time / constant)
    if time is not None:
        decay = math.exp(-time / constant)
        needed = loss * ((design - outdoor) - (setback - outdoor) * decay) / (1.0 - decay)
        if power is None:
            out["required_power"] = needed
            out["preheat_factor"] = needed / steady
            out["preheat_energy"] = needed * time / 1000.0
            out["steady_temperature"] = outdoor + needed / loss
            out["final_temperature"] = design
        else:
            out["required_power"] = needed
        if needed > 5.0 * steady:
            ctx.warn(
                "large_power", "The plant has to put in more than five times the steady load, which few plants can."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Preheating of an intermittently heated building: the time it takes and the power it needs",
        version="1.0.0",
        summary=(
            "Time a building takes to come back from its setback temperature to its design temperature with a "
            "given heating power, or the power it needs to be back in a given time, from the lumped capacity of "
            "the building: one temperature, one loss coefficient and one thermal mass."
        ),
        keywords=(
            "preheat time",
            "intermittent heating",
            "setback recovery",
            "lumped capacity of a building",
            "warm up power",
            "night setback",
            "预热时间",
            "间歇供暖",
            "预热负荷",
            "集总热容",
            "温控回升",
        ),
        inputs=(
            Param(
                "loss_coefficient",
                "Heat the building loses per degree: the sum of the envelope and the air, worked out at the design condition.",
                unit="W/K",
                symbol="UA",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "capacity",
                "Thermal mass of the building that takes part in the swing: the heat it stores per degree. About 60 to 150 kJ/K for every m² of floor in a light building, 150 to 400 kJ/K in a heavy one.",
                unit="kJ/K",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e9,
            ),
            Param(
                "design_temperature",
                "Temperature the room is to reach.",
                unit="degC",
                symbol="t_n",
                hard_min=5.0,
                hard_max=40.0,
                default=18.0,
                default_reason="a heated room of a dwelling",
            ),
            Param(
                "setback_temperature",
                "Temperature the room has fallen to before the preheating starts.",
                unit="degC",
                symbol="t_b",
                hard_min=-30.0,
                hard_max=40.0,
            ),
            Param(
                "outdoor_temperature",
                "Temperature outdoors during the preheating.",
                unit="degC",
                symbol="t_w",
                hard_min=-50.0,
                hard_max=25.0,
            ),
            Param(
                "power",
                "Heat the plant can put into the building while it preheats. Give this, or the time.",
                unit="W",
                symbol="Q_p",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "time",
                "Time the preheating may take. Give this, or the power.",
                unit="h",
                symbol="τ",
                hard_min=0.0,
                hard_max=240.0,
                required=False,
            ),
        ),
        outputs=(
            Output("preheat_time", "Time the building takes to reach the design temperature.", "h", "τ"),
            Output("required_power", "Heat the plant has to put in to be there in time.", "W", "Q_p"),
            Output("steady_load", "Heat the building loses at the design temperature.", "W", "Q_0"),
            Output("preheat_factor", "Preheating power over the steady load.", "1", "β_p"),
            Output("time_constant", "Thermal time constant of the building, C over UA.", "h", "T"),
            Output("final_temperature", "Temperature the building reaches in the given time.", "degC", "t_e"),
            Output("steady_temperature", "Temperature the building would settle at with this power.", "degC", "t_s"),
            Output("preheat_energy", "Heat the plant puts in over the preheating.", "kW*h", "E"),
        ),
        formulas=(
            "t(τ) = t_w + Q_p/UA + (t_b − t_w − Q_p/UA)·e^(−τ·UA/C)",
            "T = C/UA",
            "τ = T·ln[(Q_p/UA + t_w − t_b)/(Q_p/UA + t_w − t_n)]",
            "Q_p = UA·(θ_n − θ_b·e^(−τ/T))/(1 − e^(−τ/T)), θ = t − t_w",
        ),
        assumptions=(
            (
                "The building is one body at one temperature: the air, the walls and what is in the room all follow "
                "the same curve."
            ),
            "The loss coefficient and the thermal mass do not change over the preheating.",
            "Outdoors stays at one temperature, and the sun and the people and the lights add nothing.",
            "The plant keeps its power until the temperature is reached.",
        ),
        limitations=(
            (
                "One time constant stands for the whole building. A heavy building really has a fast part, the air "
                "and the furniture, and a slow one, the walls; the air comes up long before the walls do, so a person "
                "feels warm earlier than this model says."
            ),
            (
                "The thermal mass that takes part depends on how long the swing is. The deeper layers of a heavy wall "
                "do not follow a swing of a few hours."
            ),
            "The power is what reaches the room, not what the boiler burns.",
            (
                "Where the plant cannot hold the power, for example because the radiators cannot give it off at their "
                "water temperature, the time is longer than this."
            ),
        ),
        sources=(
            own(
                "Lumped capacity of a building",
                "The building is one body: its heat balance is C·dt/dτ = Q_p − UA·(t − t_w), whose solution is the exponential curve above. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-2001",
            "mechanical/N-2007",
            "mechanical/N-7207",
            "mechanical/N-8406",
        ),
        formula=_formula,
    )
)
