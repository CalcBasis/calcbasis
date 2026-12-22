"""mechanical/F-2011 — flow ripple of a piston pump by its number of pistons."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import DISPLACEMENT_HINT, speed
from ._oil import positive

CALC_ID = "mechanical/F-2011"

RIPPLE = Source(
    title="CalcBasis derivation: sum of the sine-shaped flows of the pistons",
    license_status="own_derivation",
    note="Added up over the pistons on the pressure side; closed forms for odd and even numbers.",
)
NPTEL_RIPPLE = Source(
    title="NPTEL lecture notes on fluid power (course 112105046), Module 5, Lecture 19",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/112105046/m5L19.pdf",
    note="Read for the number of pistons on the pressure side and for the statement that an even number gives a larger "
    "and slower ripple, which leakage and compression of a real pump partly even out.",
)
MACHINE_DESIGN = Source(
    title="Hydraulic accumulators tame shock and vibration",
    publisher="Machine Design",
    license_status="method_cited",
    url="https://www.machinedesign.com/news/hydraulic-accumulators-tame-shock-and-vibration",
    note="Read for one example: a pump with nine pistons at 1725 rpm gives 15 525 pulses per minute, about 260 Hz.",
)


def _formula(v, ctx):
    z = int(round(v["piston_count"]))
    half = math.pi / (2 * z) if z % 2 else math.pi / z
    ripple = half * math.tan(half / 2.0)
    pulses = 2 * z if z % 2 else z
    out = {
        "flow_ripple": ripple,
        "highest_flow_ratio": half / math.sin(half),
        "lowest_flow_ratio": half / math.tan(half),
        "pulses_per_turn": float(pulses),
    }
    if v["speed"] is not None:
        out["pulse_frequency"] = pulses * v["speed"] / 60.0
        out["piston_frequency"] = z * v["speed"] / 60.0
        if v["displacement"] is not None:
            mean = v["displacement"] * v["speed"] / 1000.0
            out["mean_flow"] = mean
            out["flow_swing"] = ripple * mean
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Piston pump flow ripple by number of pistons, odd or even",
        version="1.0.0",
        summary=(
            "Geometric flow ripple of an axial or radial piston pump from its number of pistons, the pulses per "
            "turn and their frequency. An odd number gives much less ripple than the next even one."
        ),
        keywords=(
            "flow ripple",
            "flow pulsation",
            "piston number",
            "odd even pistons",
            "pulsation frequency",
            "pump noise",
            "non-uniformity",
            "流量脉动",
            "脉动率",
            "柱塞数",
            "奇数柱塞",
            "脉动频率",
            "泵噪声",
        ),
        inputs=(
            Param(
                "piston_count",
                "Number of pistons, all the same and evenly spaced.",
                symbol="z",
                hard_min=3.0,
                hard_max=30.0,
                whole=True,
            ),
            speed("pump, to get the frequency", required=False),
            positive(
                "displacement",
                f"Displacement of the pump, to get the flow. {DISPLACEMENT_HINT}",
                "cm**3/rev",
                "V_g",
                required=False,
            ),
        ),
        outputs=(
            Output("flow_ripple", "Highest less lowest flow, over the mean flow.", "1", "δ"),
            Output("pulses_per_turn", "Pulses in one turn.", "1", "z_p"),
            Output("pulse_frequency", "Frequency of the pulses.", "Hz", "f_p"),
            Output(
                "piston_frequency",
                "Pistons that start to deliver in a second: the pitch of the pressure pulses from "
                "the compression of the oil.",
                "Hz",
                "f_z",
            ),
            Output("flow_swing", "Highest less lowest flow.", "L/min", "ΔQ"),
            Output("mean_flow", "Mean geometric flow.", "L/min", "Q_m"),
            Output("highest_flow_ratio", "Highest flow over the mean.", "1", "q_max"),
            Output("lowest_flow_ratio", "Lowest flow over the mean.", "1", "q_min"),
        ),
        formulas=(
            "odd z: β = π/(2·z), z_p = 2·z",
            "even z: β = π/z, z_p = z",
            "δ = β·tan(β/2)",
            "q_max = β/sin β, q_min = β/tan β",
            "f_p = z_p·n, f_z = z·n",
            "Q_m = V_g·n, ΔQ = δ·Q_m",
        ),
        assumptions=(
            ("Each piston moves like a sine and delivers as soon as it turns back."),
            ("No leakage, no compression of the oil."),
        ),
        limitations=(
            (
                "The compression of the oil when a piston meets the pressure side adds a ripple that is often "
                "larger than the geometric one."
            ),
            ("Not for gear and vane pumps."),
        ),
        sources=(
            RIPPLE,
            NPTEL_RIPPLE,
            MACHINE_DESIGN,
        ),
        related=(
            "mechanical/F-2104",
            "mechanical/F-2105",
            "mechanical/F-1413",
            "mechanical/F-6004",
        ),
        formula=_formula,
    )
)
