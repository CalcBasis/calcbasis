"""Shared inputs and rules of API 650, Appendix E (IDs T-60xx)."""

from __future__ import annotations

import math

from calcbasis import Param

from ._common import GRAVITY, WATER, optional_zero, positive

IMPULSIVE = positive(
    "impulsive_acceleration", "Impulsive design acceleration in g, from mechanical/T-6001.", None, "A_i"
)
CONVECTIVE = positive(
    "convective_acceleration", "Convective design acceleration in g, from mechanical/T-6001.", None, "A_c"
)
VERTICAL = optional_zero(
    "vertical_acceleration",
    "Vertical design acceleration in g, where the purchaser asks for it.",
    None,
    "A_v",
    "vertical acceleration not specified",
    hard_max=1.0,
)
LEVEL = positive("liquid_level", "Highest design liquid level.", "m", "H")
RINGWALL_MOMENT = positive(
    "ringwall_moment", "Overturning moment at the base of the shell, from mechanical/T-6004.", "kN*m", "M_rw"
)
IMPORTANCE = positive(
    "importance_factor",
    "Importance factor: 1.0, 1.25 or 1.5 for seismic use group I, II or III.",
    None,
    "I",
    required=False,
    default=1.0,
    default_reason="seismic use group I",
)


def damping(text: str = "Factor from 5 % to 0.5 % damping for sloshing.") -> Param:
    return positive(
        "damping_factor",
        text,
        None,
        "K",
        required=False,
        default=1.5,
        default_reason="the value of API 650, Appendix E",
    )


def effective(diameter: float, level: float, gravity: float) -> dict[str, float]:
    """Weights in kN and arms in m of the impulsive and the convective part of the liquid (E.6.1.1 and E.6.1.2)."""
    ratio = diameter / level
    total = gravity * WATER * GRAVITY * math.pi * diameter**2 / 4.0 * level / 1000.0
    a, b = 0.866 * ratio, 3.67 / ratio
    if ratio >= 4.0 / 3.0:
        impulsive = math.tanh(a) / a
        arm, slab = 0.375, 0.375 * (1.0 + 1.333 * (a / math.tanh(a) - 1.0))
    else:
        impulsive = 1.0 - 0.218 * ratio
        arm, slab = 0.5 - 0.094 * ratio, 0.5 + 0.060 * ratio
    # cosh/sinh and 1/sinh stay finite for slim tanks where cosh itself would overflow.
    coth, csch = 1.0 / math.tanh(b), 2.0 * math.exp(-b) / (1.0 - math.exp(-2.0 * b))
    return {
        "total": total,
        "impulsive": impulsive * total,
        "convective": 0.230 * ratio * math.tanh(b) * total,
        "impulsive_arm": arm * level,
        "convective_arm": (1.0 - (coth - csch) / b) * level,
        "impulsive_slab_arm": slab * level,
        "convective_slab_arm": (1.0 - (coth - 1.937 * csch) / b) * level,
    }
