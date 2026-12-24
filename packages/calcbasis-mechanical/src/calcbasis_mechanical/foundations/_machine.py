"""Machine foundations: the response of a block on springs, and shared inputs (IDs C-80xx to C-84xx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

SCOPE = "Follows GB 50040-2020. Values measured on site come first; the calculated ones are for when there are none."
SCOPE_FREE = "Structural dynamics, not tied to one code."
RIGID = "The block is rigid and moves on linear springs with viscous damping, in a steady vibration of one frequency."
SOIL_CLASS = Param(
    "soil_class",
    "Class of the soil below the foundation, or of the soil at the tips of the piles, from Table 3.3.5 of the standard. Class 1 is the best.",
    kind="choice",
    choices=("1", "2", "3", "4"),
    required=False,
)
REDUCTION = Param(
    "stiffness_source",
    "Where stiffness and damping come from. calculated_ground: natural ground, calculated to 3.4.2 to 3.4.10; the displacement is then reduced (3.4.11). other: tests, piles, presses and impact machines, no reduction.",
    kind="choice",
    choices=("calculated_ground", "other"),
    default="other",
    default_reason="no reduction, on the safe side",
)
SPEED = Param(
    "speed",
    "Speed that belongs to this force. For forces of the second order give twice the speed of the machine.",
    unit="rpm",
    symbol="n",
    hard_min=0.0,
    hard_min_exclusive=True,
)
DAMPING_REASON = "damping is below critical"


def angular(speed: float) -> float:
    """Angular speed in rad/s from rpm."""
    return 2.0 * math.pi * speed / 60.0


def amplification(omega: float, natural: float, damping: float, calc_id: str) -> float:
    """Dynamic factor of one mode under a force of constant amplitude."""
    r = omega / natural
    square = (1.0 - r * r) ** 2 + (2.0 * damping * r) ** 2
    if square < 1e-12:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the machine runs at a natural frequency without damping, so the vibration has no limit.",
            hint="Give the damping ratio, or change the foundation.",
        )
    return 1.0 / math.sqrt(square)


def warn_resonance(ratio: float, ctx, name: str = "resonance") -> None:
    if 0.8 <= ratio <= 1.25:
        ctx.warn(
            name,
            f"The speed is {ratio:.3g} times a natural frequency: close to resonance. Small errors in the stiffness change the result a lot.",
        )


def embedment(depth: float, area: float) -> float:
    """Depth ratio, at most 0.6 (GB 50040, 3.4.7)."""
    return min(depth / math.sqrt(area), 0.6)


def damping(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(
        name, text, unit="1", symbol=symbol, required=required, hard_min=0.0, hard_max=1.0, range_reason=DAMPING_REASON
    )
