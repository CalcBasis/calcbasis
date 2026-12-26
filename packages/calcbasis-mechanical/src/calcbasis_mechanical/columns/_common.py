"""Shared inputs and relations of the distillation, absorption and stripping calculations.

Units inside the formulas: temperatures in °C, pressures in kPa, molar flows in kmol/h, compositions as mole fractions
unless a description says mole ratio.
"""

from __future__ import annotations

from collections.abc import Callable

from calcbasis import CalcError, Param, Source

R_GAS = 8.314462618  # J/(mol·K)
ZERO = 273.15


def own(title: str, note: str) -> Source:
    return Source(title=title, publisher="CalcBasis", license_status="own_derivation", note=note)


def positive(name: str, description: str, unit: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kwargs)


def temperature(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit="degC", symbol=symbol, hard_min=-ZERO, hard_max=2000.0, **kwargs)


def fraction(name: str, description: str, symbol: str, **kwargs) -> Param:
    return Param(name, description, unit="1", symbol=symbol, hard_min=0.0, hard_max=1.0, **kwargs)


def inner_fraction(name: str, description: str, symbol: str, **kwargs) -> Param:
    """A share that can be neither 0 nor 1."""
    limits = {"hard_min": 0.0, "hard_min_exclusive": True, "hard_max": 1.0 - 1e-9}
    return Param(name, description, unit="1", symbol=symbol, **limits, **kwargs)


def scope_error(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("out_of_scope", f"{calc_id}: {text} No result is returned.", hint=hint)


def value_error(calc_id: str, text: str, hint: str) -> CalcError:
    return CalcError("invalid_value", f"{calc_id}: {text}", hint=hint)


def one_of(calc_id: str, v, *names: str) -> str:
    """The single input that was given out of several that exclude each other."""
    given = [name for name in names if v[name] is not None]
    if len(given) != 1:
        raise CalcError(
            "invalid_value" if given else "missing_input",
            f"{calc_id}: give exactly one of {', '.join(names)}.",
            hint="The others follow from it.",
        )
    return given[0]


def bisect(f: Callable[[float], float], low: float, high: float, steps: int = 200) -> float:
    """Zero of a function that is negative at low and positive at high."""
    for _ in range(steps):
        middle = 0.5 * (low + high)
        if f(middle) < 0.0:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)
