"""Countercurrent stripping of a dilute substance from water with clean air."""

from __future__ import annotations

import math

from ._common import scope_error


def _log(calc_id: str, ratio: float, factor: float) -> float:
    inner = ratio * (1.0 - 1.0 / factor) + 1.0 / factor
    if inner <= 1e-12:
        raise scope_error(
            calc_id,
            f"the stripping factor must be above {1.0 - 1.0 / ratio:.4g} for this outlet, and it is {factor:.4g}.",
            "Give more air or warmer water.",
        )
    return math.log(inner)


def strip_stages(calc_id: str, ratio: float, factor: float) -> float:
    """Ideal stages for the ratio of the contents of the water at inlet and outlet."""
    if abs(factor - 1.0) < 1e-6:
        return ratio - 1.0
    return _log(calc_id, ratio, factor) / math.log(factor)


def strip_units(calc_id: str, ratio: float, factor: float) -> float:
    """Overall transfer units of the water."""
    if abs(factor - 1.0) < 1e-6:
        return ratio - 1.0
    return factor / (factor - 1.0) * _log(calc_id, ratio, factor)
