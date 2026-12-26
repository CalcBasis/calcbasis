"""mechanical/N-1212 — time ventilation needs to clear the air."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-1212"


def _formula(v, ctx):
    rate = v["air_changes"] / v["mixing_factor"] + v["removal"]
    target = v["removal_target"]
    out = {
        "rate": rate,
        "time": -math.log(1.0 - target) / rate * 60.0,
        "time_90": math.log(10.0) / rate * 60.0,
        "time_99": math.log(100.0) / rate * 60.0,
        "time_999": math.log(1000.0) / rate * 60.0,
        "time_constant": 1.0 / rate * 60.0,
    }
    start = v["initial_level"]
    if start is not None:
        if start <= v["supply_level"]:
            raise CalcError(
                "out_of_scope",
                "The room starts at or below the level of the air that is let in, so that air cannot clear it.",
                hint="Give a starting level above the level of the supply air, or treat the room as already clear.",
            )
        out["level_at_target"] = v["supply_level"] + (start - v["supply_level"]) * (1.0 - target)
    if v["elapsed"] is not None:
        share = 1.0 - math.exp(-rate * v["elapsed"] / 60.0)
        out["removed_after"] = share
        if start is not None:
            out["level_after"] = v["supply_level"] + (start - v["supply_level"]) * (1.0 - share)
    if v["mixing_factor"] > 3.0:
        ctx.warn(
            "poor_mixing",
            "A mixing factor over three stands for air that largely short circuits, and then a single exponential says little about the room.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Time ventilation needs to clear a given part of what is in the air",
        version="1.0.0",
        summary=(
            "Time a room needs to clear a given part of a gas or a particle that is in its air, from the first "
            "order decay of a well stirred room: the air changes and whatever settles or decays inside the room "
            "work together, a mixing factor allows for air that short circuits, and the clean air that is let in "
            "sets the level the room can never go below."
        ),
        keywords=(
            "purge time of a room",
            "air changes and removal",
            "exponential decay of a contaminant",
            "wait before entering a room",
            "recovery time of ventilation",
            "净化时间",
            "换气次数与自净",
            "污染物指数衰减",
            "重新进入房间",
            "恢复时间",
        ),
        inputs=(
            Param(
                "air_changes",
                "Air changes the room gets of air that is clean of this pollutant, the outdoor air and the filtered recirculation together.",
                unit="1/h",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "removal",
                "Part of the pollutant in the room that is taken out in an hour by settling, by sticking to surfaces, by decay or by a cleaner that stands in the room.",
                unit="1/h",
                symbol="κ",
                hard_min=0.0,
                hard_max=100.0,
                default=0.0,
                default_reason="nothing is taken out apart from the air",
            ),
            Param(
                "mixing_factor",
                "Mixing factor of the room: 1 where the air is well mixed, 2 to 3 where part of the supply goes straight to the exhaust.",
                unit="1",
                symbol="k",
                hard_min=1.0,
                hard_max=10.0,
                default=1.0,
                default_reason="air that is well mixed",
            ),
            Param(
                "removal_target",
                "Part of what is in the air that has to be gone.",
                symbol="x",
                hard_max=1.0,
                hard_min=0.01,
                default=0.99,
                default_reason="ninety-nine per cent",
            ),
            Param(
                "initial_level",
                "Level the room starts at. Leave it out where only the time matters.",
                unit="mg/m**3",
                symbol="C_0",
                hard_min=0.0,
                hard_max=1.0e6,
                required=False,
            ),
            Param(
                "supply_level",
                "Level of the air that is let in. The room can never go below it.",
                unit="mg/m**3",
                symbol="C_s",
                hard_min=0.0,
                hard_max=1.0e6,
                default=0.0,
                default_reason="air that is clean of this pollutant",
            ),
            Param(
                "elapsed",
                "Time that has passed, to report what is left after it. Leave it out where only the target matters.",
                unit="min",
                symbol="τ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("time", "Time the room needs to reach the target.", "min", "τ"),
            Output("time_90", "Time for ninety per cent.", "min", "τ_90"),
            Output("time_99", "Time for ninety-nine per cent.", "min", "τ_99"),
            Output("time_999", "Time for ninety-nine point nine per cent.", "min", "τ_999"),
            Output("rate", "Rate the level falls at, the air and the removal of the room together.", "1/h", "λ"),
            Output("time_constant", "Time the level needs to fall to a bit over a third of what it was.", "min", "τ_e"),
            Output("level_at_target", "Level the room is at when it reaches the target.", "mg/m**3", "C_τ"),
            Output("level_after", "Level that is left after the time that was given.", "mg/m**3", "C_1"),
            Output("removed_after", "Part that is gone after the time that was given.", "1", "x_1"),
        ),
        formulas=(
            "λ = n/k + κ",
            "C(τ) = C_s + (C_0 − C_s)·e^(−λτ)",
            "τ = −ln(1 − x)/λ",
            "τ_e = 1/λ",
        ),
        assumptions=(
            (
                "The air of the room is well mixed, apart from the mixing factor that stands in for the part of the "
                "supply that short circuits."
            ),
            "Nothing makes the pollutant while the room clears: whoever or whatever made it has gone.",
            ("The air that is let in carries the level that is given for it, and it is the level the room tends to."),
            "The air changes and the removal of the room do not change over the time.",
        ),
        limitations=(
            (
                "A room that is not mixed does not follow one exponential at all. The mixing factor is a rough "
                "allowance, not a model of the air pattern."
            ),
            (
                "The time says nothing about whether the level that is reached is safe. That comes from the limit for "
                "the substance."
            ),
            (
                "Where the air that is let in carries some of the pollutant, the share that can be removed is only "
                "the part above that level, and the target is counted on that part."
            ),
            (
                "Where something keeps making the pollutant, the room settles at a level instead of emptying; work "
                "that out with mechanical/N-1204 or mechanical/N-3407."
            ),
        ),
        sources=(
            own(
                "Time to clear the air of a well stirred room",
                "The level of a well stirred room falls as one exponential whose rate is the air changes of clean air plus whatever the room itself takes out. Solving that for the part that has to be gone gives the time.",
            ),
        ),
        related=(
            "mechanical/N-1204",
            "mechanical/N-3309",
            "mechanical/N-1205",
            "mechanical/N-3407",
        ),
        formula=_formula,
    )
)
