"""Shared inputs and arithmetic of the snap fits (M-8305, M-8306)."""

from __future__ import annotations

import math

from calcbasis import Param, Source

from ._press_fit import friction

SLOPE = Source(
    title="Snap edge sliding over its counterpart",
    license_status="own_derivation",
    note="On a slope with the angle α to the direction of joining, a side force Q needs the joining force Q·(μ + tan α)/(1 − μ·tan α). When μ·tan α reaches 1 "
    "the slope locks and the joint does not open by pulling.",
)
MU = friction("friction", "Friction coefficient between both parts.", "μ", required=True)


def slope(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="deg", symbol=symbol, hard_min=0.0, hard_min_exclusive=True, hard_max=90.0)


def slide(side: float, angle: float, mu: float) -> float | None:
    """Joining or parting force; None if the slope locks."""
    if angle >= 90.0:
        return None
    rise = math.tan(math.radians(angle))
    if mu * rise >= 1.0:
        return None
    return side * (mu + rise) / (1.0 - mu * rise)
