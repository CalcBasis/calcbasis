"""Release of dissolved gases when the pressure over a liquid falls."""

from __future__ import annotations

from ._common import bisect


def release(amounts: list[float], held: list[float]) -> list[float]:
    """Moles of each gas set free at equilibrium.

    held is the amount of each gas that stays dissolved under an atmosphere of that gas alone at this pressure.
    """
    if sum(n / h for n, h in zip(amounts, held, strict=True)) <= 1.0:
        return [0.0] * len(amounts)
    whole = bisect(lambda g: 1.0 - sum(n / (g + h) for n, h in zip(amounts, held, strict=True)), 0.0, sum(amounts))
    return [n * whole / (whole + h) for n, h in zip(amounts, held, strict=True)]
