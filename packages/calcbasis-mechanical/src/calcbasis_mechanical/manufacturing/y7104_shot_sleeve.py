"""mechanical/Y-7104 — shot sleeve fill and critical slow shot speed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, SHALLOW_WAVE, scope_error

CALC_ID = "mechanical/Y-7104"


def _filled(half_angle: float) -> float:
    """Area of a round section filled up to a half angle, over radius squared."""
    return half_angle - math.sin(half_angle) * math.cos(half_angle)


def _formula(v, ctx):
    radius, length = v["sleeve_diameter"] / 2000.0, v["sleeve_length"] / 1000.0
    fill = v["metal_volume"] / 1e6 / (math.pi * radius**2 * length)
    if fill >= 1.0:
        raise scope_error(CALC_ID, "the metal does not fit into the sleeve.", "Use a larger or longer sleeve.")
    if fill < 0.01:
        raise scope_error(CALC_ID, "less than 1 % of the sleeve is filled.", "Check volume and sleeve.")
    low, high = 0.0, math.pi
    for _ in range(80):
        half = 0.5 * (low + high)
        low, high = (half, high) if _filled(half) < fill * math.pi else (low, half)
    start = 0.5 * (low + high)
    # Simpson's rule over the half angle; the integrand is smooth
    steps = 400
    width = (math.pi - start) / steps
    total = 0.0
    for i in range(steps + 1):
        angle = start + i * width
        sine = max(0.0, math.sin(angle))
        value = math.sqrt(2.0 * GRAVITY * radius * sine / _filled(angle)) * sine
        total += value * (1.0 if i in (0, steps) else 4.0 if i % 2 else 2.0)
    speed = total * width / 3.0
    travel = length * (1.0 - fill)
    if fill < 0.4:
        ctx.warn("little_metal", "The sleeve is less than 40 % full: much air must escape through the cavity.")
    return {
        "fill_ratio": 100.0 * fill,
        "depth": 1000.0 * radius * (1.0 - math.cos(start)),
        "critical_speed": speed,
        "fill_travel": 1000.0 * travel,
        "slow_time": travel / speed,
        "biscuit_limit": 1000.0 * length * fill,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shot sleeve fill and critical slow shot speed",
        version="1.0.0",
        summary="Share of a horizontal shot sleeve that the metal fills, its depth, and the plunger speed at which the wave just reaches the top of the sleeve, so no air is rolled in, with the time of the slow phase.",
        keywords=(
            "shot sleeve",
            "fill ratio",
            "critical plunger speed",
            "slow shot",
            "cold chamber",
            "压射室",
            "充满度",
            "慢压射",
            "低速压射",
            "临界速度",
        ),
        inputs=(
            Param(
                "sleeve_diameter",
                "Inside diameter of the sleeve.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sleeve_length",
                "Length from the plunger to the parting plane at the start.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "metal_volume",
                "Volume of metal poured.",
                unit="cm**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("fill_ratio", "Metal volume over sleeve volume.", "percent", "φ_f"),
            Output("depth", "Depth of the metal at rest.", "mm", "h_0"),
            Output("critical_speed", "Critical speed of the plunger.", "m/s", "v_c"),
            Output("fill_travel", "Travel until the sleeve is full.", "mm", "s"),
            Output("slow_time", "Time of this travel at the critical speed.", "s", "t_s"),
            Output("biscuit_limit", "Length of a full sleeve that the metal takes.", "mm", "L_m"),
        ),
        formulas=(
            "φ_f = V/(π·D²·L/4)",
            "v_c = ∫ √(g·b/A) dh from h_0 to D, b width and A area of the metal at depth h",
            "s = L·(1 − φ_f)",
        ),
        assumptions=(
            "The metal is at rest when the plunger starts, and the plunger moves with constant speed.",
            "Shallow-water waves without friction; the wave is long compared with the depth.",
        ),
        limitations=(
            "Real plungers are accelerated, and a wave that comes back from the end of the sleeve changes the picture.",
            "Metal that freezes at the wall of the sleeve is not counted.",
            "Good practice stays near the critical speed: a slower plunger lets the wave run ahead, a faster one rolls it over.",
        ),
        sources=(SHALLOW_WAVE,),
        related=(
            "mechanical/Y-7105",
            "mechanical/Y-7101",
        ),
        formula=_formula,
    )
)
