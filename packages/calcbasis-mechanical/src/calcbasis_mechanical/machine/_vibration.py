"""Shared source, inputs and helpers of the shaft vibration calculations (M-2104 to M-2109)."""

from __future__ import annotations

import math

from calcbasis import Param

GRAVITY = 9.80665  # m/s²
NEAR = 0.2  # NASA RP-1123: within about 20 % of a critical speed a detailed analysis is desirable

OPERATING_SPEED = Param(
    "operating_speed",
    "Operating speed, to compare with the critical speed (optional).",
    unit="rpm",
    symbol="n",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
ELASTIC_MODULUS = Param(
    "elastic_modulus",
    "Modulus of elasticity of the shaft.",
    unit="MPa",
    symbol="E",
    default=206000.0,
    default_reason="steel",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def rpm(omega: float) -> float:
    return omega * 30.0 / math.pi


def compare_speed(ctx, out: dict, speed: float | None, critical: float) -> None:
    """Add the speed ratio and warn when the operating speed is close to or above the critical speed."""
    if speed is None:
        return
    ratio = speed / critical
    out["speed_ratio"] = ratio
    if abs(ratio - 1.0) <= NEAR:
        ctx.warn(
            "near_critical_speed",
            f"The operating speed is {ratio * 100:.0f} % of the critical speed. Within about 20 % the vibration can "
            "be large and a detailed rotor dynamics analysis is advisable.",
        )
    elif ratio > 1.0:
        ctx.warn(
            "above_critical_speed",
            "The shaft runs above this critical speed: it must pass through it at every start and stop, and the "
            "higher critical speeds have to be checked.",
        )
