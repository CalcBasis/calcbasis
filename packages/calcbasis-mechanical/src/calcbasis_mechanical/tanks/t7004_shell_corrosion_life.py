"""mechanical/T-7004 — corrosion rate, life and inspection intervals of a tank shell (API 653)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive
from ._inservice import INSPECTOR, OTHER_EDITIONS, api653

CALC_ID = "mechanical/T-7004"


def _formula(v, ctx):
    given = v["corrosion_rate"]
    pair = (v["previous_thickness"], v["years_between"])
    if (pair[0] is None) != (pair[1] is None) or (given is not None and pair[0] is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give either corrosion_rate, or previous_thickness with years_between.",
            hint="Leave out all three if the corrosion rate is not known.",
        )
    measured, smallest = v["measured_thickness"], v["minimum_thickness"]
    spare = measured - smallest
    out = {"corrosion_allowance_left": spare}
    if spare < 0.0:
        ctx.warn("too_thin", "The shell is already below the smallest thickness.")
    if given is None and pair[0] is None:
        ctx.warn("rate_unknown", "Without a corrosion rate the thickness has to be measured every 5 years.")
        return out | {
            "visual_interval": 5.0 if spare > 0.0 else 0.0,
            "ultrasonic_interval": 5.0 if spare > 0.0 else 0.0,
        }
    rate = given if given is not None else (pair[0] - measured) / pair[1]
    if rate < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plate is thicker than at the earlier inspection.",
            hint="Compare readings of the same spot, or enter a corrosion rate.",
        )
    out["corrosion_rate"] = rate
    left = max(spare, 0.0)
    if rate == 0.0:
        ctx.warn("no_corrosion", "No loss was measured, so only the longest intervals of the standard count.")
        return out | {"visual_interval": 5.0 if left > 0.0 else 0.0, "ultrasonic_interval": 15.0 if left > 0.0 else 0.0}
    return out | {
        "remaining_life": left / rate,
        "visual_interval": min(5.0, left / (4.0 * rate)),
        "ultrasonic_interval": min(15.0, left / (2.0 * rate)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 653 shell corrosion rate and inspection interval",
        version="1.0.0",
        summary=(
            "Corrosion rate and remaining life of a tank shell from two thickness readings, and the longest time to the "
            "next external inspection and the next ultrasonic measurement."
        ),
        keywords=(
            "tank shell remaining life",
            "API 653 inspection interval",
            "RCA/4N RCA/2N",
            "ultrasonic thickness interval tank",
            "储罐检验周期",
            "罐壁腐蚀速率",
            "罐壁剩余寿命",
        ),
        inputs=(
            positive("measured_thickness", "Thickness measured now.", "mm", "t_m"),
            positive("minimum_thickness", "Smallest acceptable thickness, from mechanical/T-7001.", "mm", "t_min"),
            positive("previous_thickness", "Thickness of the same spot at the earlier inspection.", "mm", "t_p", False),
            positive("years_between", "Time between the two readings.", "year", "a", False),
            Param(
                "corrosion_rate",
                "Corrosion rate, if it is known from other tanks.",
                unit="mm/year",
                symbol="N_g",
                required=False,
                hard_min=0.0,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("corrosion_rate", "Corrosion rate of the shell.", "mm/year", "N"),
            Output("corrosion_allowance_left", "Plate that may still corrode.", "mm", "RCA"),
            Output("remaining_life", "Time until the smallest thickness is reached.", "year", "RL"),
            Output("visual_interval", "Longest time to the next external inspection.", "year", "T_v"),
            Output("ultrasonic_interval", "Longest time to the next thickness measurement.", "year", "T_u"),
        ),
        formulas=(
            "N = (t_p − t_m)/a, or the given rate N_g",
            "RCA = t_m − t_min, RL = RCA/N",
            "T_v = min(5 years, RCA/(4·N))",
            "T_u = min(15 years, RCA/(2·N)), 5 years if N is not known",
        ),
        assumptions=("The plate goes on corroding at the same rate.",),
        limitations=(
            OTHER_EDITIONS,
            INSPECTOR,
            "Local law can ask for shorter intervals. The monthly look at the tank from the ground stays.",
            "The time to the next internal inspection follows from the bottom; see mechanical/T-7005.",
        ),
        sources=(api653("6.3.2.1 and 6.3.3.2", "Intervals for the external inspection and the measurement."),),
        related=("mechanical/T-7001", "mechanical/T-7005", "mechanical/P-239", "mechanical/V-1314"),
        formula=_formula,
    )
)
