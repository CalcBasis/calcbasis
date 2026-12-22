"""mechanical/F-8201 — pressure surge when a valve closes in a hydraulic line."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS, pressure
from ._lines import LINE_BORE, LINE_FLOW, velocity_of
from ._oil import DENSITY, oil_modulus, positive

CALC_ID = "mechanical/F-8201"


def _formula(v, ctx):
    speed = velocity_of(v["flow"], v["bore"])
    wave = math.sqrt(1e6 * v["bulk_modulus"] / v["density"])
    full = v["density"] * wave * speed / 1e5
    period = 2.0 * v["length"] / wave
    closing = v["closing_time"] / 1000.0
    rise = full if closing <= period else full * period / closing
    peak = v["working_pressure"] + rise
    if v["allowable_pressure"] is not None and peak > v["allowable_pressure"]:
        ctx.warn(
            "surge_above_allowable",
            f"The peak of {peak:.0f} bar is above the allowable {v['allowable_pressure']:g} bar. Close the valve more "
            "slowly, use a larger line or put an accumulator next to the valve.",
        )
    return {
        "pressure_rise": rise,
        "peak_pressure": peak,
        "full_surge": full,
        "reflection_time": 1000.0 * period,
        "velocity": speed,
        "wave_speed": wave,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure surge from a closing valve in a hydraulic line",
        version="1.0.0",
        summary=(
            "Pressure peak in a hydraulic line when a valve stops the oil: the full Joukowsky surge ρ·c·v if the "
            "valve closes before the wave is back, and a share of it if it closes more slowly. The softness of hoses "
            "enters through the effective bulk modulus."
        ),
        keywords=(
            "pressure surge",
            "oil hammer",
            "Joukowsky",
            "valve closing",
            "pressure spike",
            "wave speed",
            "shock",
            "液压冲击",
            "阀关闭冲击",
            "油锤",
            "压力波速",
            "压力尖峰",
        ),
        inputs=(
            LINE_FLOW,
            LINE_BORE,
            Param(
                "length",
                "Length of the line from the valve back to the accumulator, tank or large volume.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DENSITY,
            oil_modulus(
                "Effective bulk modulus of the oil with the pipe or hose, see mechanical/F-1204 and mechanical/F-1205."
            ),
            Param(
                "closing_time",
                "Time in which the valve stops the flow; 0 for a sudden stop.",
                unit="ms",
                symbol="t_c",
                hard_min=0.0,
            ),
            pressure(
                "working_pressure",
                "Pressure before the valve closes.",
                "p_0",
                required=False,
                default=0.0,
                default_reason="only the rise is asked for",
            ),
            positive("allowable_pressure", "Highest pressure allowed in the line.", "bar", "p_all", required=False),
        ),
        outputs=(
            Output("pressure_rise", "Pressure rise at the valve.", "bar", "Δp"),
            Output("peak_pressure", "Working pressure plus rise.", "bar", "p_max"),
            Output("full_surge", "Rise for a sudden stop.", "bar", "Δp_J"),
            Output("reflection_time", "Time for the wave to run to the far end and back.", "ms", "t_r"),
            Output("velocity", "Velocity of the oil before the valve closes.", "m/s", "v"),
            Output("wave_speed", "Speed of the pressure wave.", "m/s", "c", True),
        ),
        formulas=(
            "v = 4·Q/(π·d²)",
            "c = √(K/ρ)",
            "t_r = 2·L/c",
            "Δp_J = ρ·c·v",
            "Δp = Δp_J for t_c ≤ t_r, Δp_J·t_r/t_c for t_c > t_r",
            "p_max = p_0 + Δp",
        ),
        assumptions=(
            "One line of constant bore with a constant pressure at its far end; friction is neglected.",
            "For a slow valve the flow falls evenly over the closing time (Michaud).",
        ),
        limitations=(
            "Most valves cut the flow only in the last part of their stroke; take the time in which the flow really "
            "falls.",
            "Moving loads that push oil against the valve are covered by mechanical/F-8203.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/F-8203", "mechanical/F-1205", "mechanical/P-503"),
        formula=_formula,
    )
)
