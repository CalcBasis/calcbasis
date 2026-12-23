"""Shared helper for purlins held by a roof or wall panel, AISI S100-16 I6."""

from __future__ import annotations

from calcbasis import CalcError


def check_range(calc_id: str, label: str, value: float, low: float | None, high: float | None, unit: str = "") -> None:
    """Refuse a value outside the range that the tests behind the rule cover."""
    tol = 1e-6
    if (low is not None and value < low * (1 - tol)) or (high is not None and value > high * (1 + tol)):
        limits = " to ".join(f"{x:g}" if x is not None else "" for x in (low, high)).strip()
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: {label} = {value:.4g}{unit} is outside the range of the rule ({limits}{unit}). No result is returned.",
            hint="Use the general member rules without the panel, tests, or a rational analysis.",
        )


def require(calc_id: str, value: float | None, name: str, why: str) -> float:
    if value is None:
        raise CalcError("missing_input", f"{calc_id}: {name} is needed. No result is returned.", hint=why)
    return value
