"""mechanical/F-9504 — time to evacuate a vacuum gripper, or the suction rate for a time."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import exactly_one
from ._oil import positive

CALC_ID = "mechanical/F-9504"

SCHMALZ_TIME = Source(
    title="Vacuum knowledge, system design example: calculation of evacuation times",
    publisher="J. Schmalz GmbH",
    license_status="method_cited",
    url="https://www.schmalz.com/en/support/know-how/vacuum-knowledge/the-vacuum-system-and-its-components/"
    "system-design-calculation-example/calculation-of-evacuation-times",
    note="Read for the formula with its factor of 1.3 and the worked example of six cups (564 cm³, 6.95 m³/h).",
)


def _formula(v, ctx):
    patm, vacuum = v["atmospheric_pressure"], v["vacuum"]
    if vacuum >= patm:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the vacuum ({vacuum:g} bar) must be smaller than the atmospheric pressure ({patm:g} bar).",
            hint="Give the vacuum as pressure below the atmosphere: 0.6 bar for a vacuum of about 60 %.",
        )
    final = patm - vacuum
    air = v["volume"] * math.log(patm / final) * v["correction_factor"]
    out = {"final_pressure": final, "free_air": v["volume"] * vacuum / patm}
    which = exactly_one(
        CALC_ID,
        v,
        ("suction_rate", "evacuation_time"),
        "Give the suction rate to get the time, or the time to get the suction rate.",
    )
    if which == "suction_rate":
        out["time"] = 60.0 * air / v["suction_rate"]
    else:
        out["required_suction_rate"] = 60.0 * air / v["evacuation_time"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Evacuation time of a vacuum gripper",
        version="1.0.0",
        summary=(
            "Time a vacuum pump or ejector needs to draw suction cups, hoses and manifold down to a vacuum, "
            "t = 1.3·V·ln(p_atm/p_e)/S, or the suction rate for a wanted time."
        ),
        keywords=(
            "evacuation time",
            "vacuum pump size",
            "ejector size",
            "suction rate",
            "vacuum generator",
            "pump-down time",
            "vacuum hose volume",
            "抽真空时间",
            "抽气时间",
            "真空发生器选型",
            "抽气速率",
            "真空泵",
            "吸盘",
        ),
        inputs=(
            positive("volume", "Volume to empty: cups, fittings, hoses, manifold and filter together.", "L", "V"),
            Param(
                "vacuum",
                "Vacuum to reach, as pressure below the atmosphere: 0.6 bar is a vacuum of about 60 %.",
                unit="bar",
                symbol="p_u",
                hard_min=0.0,
                soft_max=0.9,
                range_reason="ejectors and pumps for handling reach about 0.6 to 0.9 bar",
            ),
            positive(
                "suction_rate",
                "Suction rate of the vacuum generator, average over the range. Give this or the time.",
                "L/min",
                "S",
                required=False,
            ),
            positive("evacuation_time", "Time allowed. Give this or the suction rate.", "s", "t", required=False),
            Param(
                "correction_factor",
                "Factor on the ideal time.",
                symbol="k",
                required=False,
                default=1.3,
                default_reason="factor in the formula of Schmalz",
                hard_min=1.0,
            ),
            positive(
                "atmospheric_pressure",
                "Atmospheric pressure at the place.",
                "bar",
                "p_atm",
                required=False,
                default=1.01325,
                default_reason="standard atmosphere at sea level",
            ),
        ),
        outputs=(
            Output("time", "Time to reach the vacuum.", "s", "t"),
            Output("required_suction_rate", "Suction rate for the time allowed.", "L/min", "S"),
            Output("final_pressure", "Absolute pressure at the end.", "bar", "p_e"),
            Output("free_air", "Air drawn off, at atmospheric pressure.", "L", "V_a"),
        ),
        formulas=(
            "p_e = p_atm − p_u",
            "t = k·V·ln(p_atm/p_e)/S",
            "S = k·V·ln(p_atm/p_e)/t",
            "V_a = V·p_u/p_atm",
        ),
        assumptions=("Tight parts and a suction rate that stays the same down to the final pressure.",),
        limitations=(
            "The suction rate of an ejector falls to zero at its final vacuum; close to it the time is much longer.",
            "Leakage through porous or rough parts is not included.",
        ),
        sources=(SCHMALZ_TIME,),
        related=("mechanical/F-9502", "mechanical/F-9503"),
        formula=_formula,
    )
)
