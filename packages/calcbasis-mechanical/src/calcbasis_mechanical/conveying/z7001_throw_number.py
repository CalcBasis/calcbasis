"""mechanical/Z-7001 — throw number and machine number of a vibrating conveyor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHAKER, G, flight, least_throw

CALC_ID = "mechanical/Z-7001"


def _formula(v, ctx):
    turning, stroke = math.pi * v["frequency"] / 30.0, v["amplitude"] / 1000.0
    peak = stroke * turning**2
    throw = peak * math.sin(math.radians(v["throw_angle"])) / (G * math.cos(math.radians(v["incline"])))
    out = {
        "machine_number": peak / G,
        "throw_number": throw,
        "peak_acceleration": peak,
        "peak_speed": stroke * turning,
    }
    if throw <= least_throw():
        start, length = flight(CALC_ID, throw)
        out["take_off"], out["flight_share"] = math.degrees(start), length / (2.0 * math.pi)
        if throw <= 1.0:
            ctx.warn("no_throw", "The material never leaves the trough: it can only creep by sliding.")
    else:
        ctx.warn("skips_cycles", "Above a throw number of 3.297 the material skips whole cycles and moves unevenly.")
    if v["wanted_throw"] is not None:
        out["needed_frequency"] = v["frequency"] * math.sqrt(v["wanted_throw"] / throw)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Throw number and machine number of a vibrating conveyor",
        version="1.0.0",
        summary="Peak acceleration of the trough over gravity, throw number, take-off and landing of the material in the cycle, and the speed for a wanted throw number.",
        keywords=(
            "throw number",
            "machine number",
            "vibration intensity",
            "vibratory conveyor",
            "shaker conveyor",
            "抛掷指数",
            "机械指数",
            "振动强度",
            "振动输送机",
            "振动筛",
        ),
        inputs=(
            Param(
                "amplitude",
                "Amplitude: half of the stroke along the line of motion.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "frequency",
                "Cycles per minute, for an unbalance drive its speed.",
                unit="rpm",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "throw_angle",
                "Angle between the line of motion and the trough.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "incline",
                "Slope of the trough, positive if it falls in the direction of flow.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="level trough",
                hard_min=-30.0,
                hard_max=45.0,
            ),
            Param(
                "wanted_throw",
                "Throw number wanted, for the speed.",
                symbol="Γ_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("machine_number", "Peak acceleration over gravity.", "1", "K"),
            Output(
                "throw_number",
                "Peak acceleration normal to the trough over the part of gravity in this direction.",
                "1",
                "Γ",
            ),
            Output("peak_acceleration", "Peak acceleration.", "m/s**2", "a_p"),
            Output("peak_speed", "Peak speed of the trough.", "m/s", "v_p"),
            Output(
                "take_off",
                "Phase of take-off, from the middle of the upward stroke; 90 deg if the material never leaves.",
                "deg",
                "φ_1",
            ),
            Output("flight_share", "Share of the cycle in the air.", "1", "τ"),
            Output("needed_frequency", "Cycles per minute for the wanted throw number.", "rpm", "n_w"),
        ),
        formulas=(
            "ω = π·n/30, K = a·ω²/g",
            "Γ = K·sin β/cos α, sin φ_1 = 1/Γ",
            "flight δ = 2·π·τ: √(Γ² − 1)·(δ − sin δ) = δ²/2 − 1 + cos δ",
            "n_w = n·√(Γ_w/Γ)",
        ),
        assumptions=(
            "The trough moves harmonically on a straight line.",
            "The material behaves like a single point that does not bounce.",
        ),
        limitations=(
            "Deep or fine layers trap air and move less than a single point.",
            "What throw number a material stands or needs is a matter of trials.",
        ),
        sources=(SHAKER,),
        related=(
            "mechanical/Z-7002",
            "mechanical/Z-7005",
            "mechanical/Z-7007",
        ),
        formula=_formula,
    )
)
