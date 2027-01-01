"""Unit layer: the only place that touches pint.

Calculations themselves work on plain floats in each parameter's canonical unit.
Pint is used at the boundary to parse, check dimensions and convert. That keeps
formula code fast, deterministic and independent of the unit library.
"""

from __future__ import annotations

import math
import re
from typing import Any

from . import errors, threads
from .errors import CalcError

DIMENSIONLESS = "1"

_ureg = None

# Spellings agents commonly produce that pint does not parse (or parses wrongly).
_ALIASES = {
    "Nm": "N*m",
    "Nmm": "N*mm",
    "kNm": "kN*m",
    "kNmm": "kN*mm",
    "N/mm2": "N/mm**2",
    "mm2": "mm**2",
    "mm3": "mm**3",
    "mm4": "mm**4",
    "m2": "m**2",
    "m3": "m**3",
    "cm2": "cm**2",
    "in2": "in**2",
    "cm3": "cm**3",
    "in3": "in**3",
    "ft3": "ft**3",
    "lbf.ft": "lbf*ft",
    "lbf.in": "lbf*in",
    "ft.lbf": "ft*lbf",
    "in.lbf": "in*lbf",
    "ft-lb": "ft*lbf",
    "in-lb": "in*lbf",
    "ft-lbf": "ft*lbf",
    "in-lbf": "in*lbf",
    "r/min": "rpm",
    "rev/min": "rpm",
    "RPM": "rpm",
    "%": "percent",
    "wt%": "percent",
    "wt.%": "percent",
    "ml/100g": "ml/hg",
    "mL/100g": "ml/hg",
    "ml/100 g": "ml/hg",
    "mL/100 g": "ml/hg",
    "min-1": "1/min",
    "gpm": "gal/min",
    "GPM": "gal/min",
    "lpm": "L/min",
    "LPM": "L/min",
    "cfm": "ft**3/min",  # pint reads cfm as a length (centi-femtometre)
    "CFM": "ft**3/min",
    "sfm": "ft/min",
    "SFM": "ft/min",
    "ipm": "in/min",
    "IPM": "in/min",
    "ipr": "in",
    "IPR": "in",
    "ipt": "in",
    "IPT": "in",
    "-": DIMENSIONLESS,
    "": DIMENSIONLESS,
    "1": DIMENSIONLESS,
    "dimensionless": DIMENSIONLESS,
}

_NUMBER_THEN_UNIT = re.compile(r"^\s*([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)\s*(.*?)\s*$")
_MAX_UNIT_LENGTH = 40

# Displacement of pumps and motors: "28 cm3/rev", "28 cc/rev", "1.71 in3/rev". A volume per revolution is that
# volume. Pint would count a revolution as 2*pi (or not know "rev"), and the result would be wrong by 6.28.
# The feed of a machine tool is read the same way: "0.2 mm/rev" and "0.1 mm/tooth" are lengths.
_PER_REVOLUTION = re.compile(r"^(?P<amount>.+?)\s*/\s*(?:revolutions?|rev|turn|r|U|tooth|teeth|flute|z)$")
_VOLUME_ALIASES = {"cc": "cm**3", "ccm": "cm**3", "cm3": "cm**3", "cm³": "cm**3", "in3": "in**3", "in³": "in**3",
                   "cu in": "in**3", "cu.in.": "in**3", "ft3": "ft**3", "l": "L", "ml": "mL"}  # fmt: skip


def get_ureg():
    """Return the shared pint registry, creating it on first use."""
    global _ureg
    if _ureg is None:
        import pint

        # cache_folder=None: no disk access, required in sandboxed runtimes.
        _ureg = pint.UnitRegistry(cache_folder=None)
    return _ureg


def warm_up() -> None:
    """Build the registry and exercise the hot path (called at Worker import time)."""
    convert(1.0, "MPa", "N/mm**2")
    convert(1.0, "N*m", "N*mm")
    convert(1.0, "mm", "m")


def _unit(unit: str, *, param: str | None = None):
    if not isinstance(unit, str):
        raise CalcError(
            errors.UNKNOWN_UNIT,
            f"Unit must be a string, got {type(unit).__name__}.",
            hint='Write units as text, for example "mm", "kN", "MPa", "N*m".',
            details={"param": param} if param else None,
        )
    text = unit.strip()
    if len(text) > _MAX_UNIT_LENGTH:
        raise CalcError(errors.UNKNOWN_UNIT, "Unit string is too long.", details={"unit": text[:60]})
    text = _ALIASES.get(text, text)
    if text == DIMENSIONLESS:
        return get_ureg().Unit("dimensionless")
    per_revolution = _PER_REVOLUTION.match(text)
    if per_revolution:
        amount = per_revolution["amount"].strip()
        try:
            base = get_ureg().Unit(_VOLUME_ALIASES.get(amount, amount))
        except Exception:
            base = None
        volume_or_length = (get_ureg().Unit("m**3").dimensionality, get_ureg().Unit("m").dimensionality)
        if base is not None and base.dimensionality in volume_or_length:
            return base
    try:
        return get_ureg().Unit(text)
    except Exception:
        raise CalcError(
            errors.UNKNOWN_UNIT,
            f'Unknown unit "{unit}"' + (f' for input "{param}".' if param else "."),
            hint='Use standard symbols such as "mm", "m", "N", "kN", "MPa", "N*m", "lbf", "in", "psi". '
            'Write products with "*" and powers with "**", for example "N*mm" or "mm**2".',
            details={"unit": unit, **({"param": param} if param else {})},
        ) from None


def _check_number(value: Any, *, param: str | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CalcError(
            errors.INVALID_VALUE,
            f"Value must be a number, got {type(value).__name__}" + (f' for input "{param}".' if param else "."),
            hint='Pass numbers as JSON numbers, for example {"value": 12, "unit": "mm"}.',
            details={"param": param} if param else None,
        )
    number = float(value)
    if not math.isfinite(number):
        raise CalcError(
            errors.INVALID_VALUE,
            "Value must be finite (not NaN or infinity)" + (f' for input "{param}".' if param else "."),
            details={"param": param} if param else None,
        )
    return number


def split_quantity(raw: Any, *, param: str | None = None, example_unit: str = "mm") -> tuple[float, str | None]:
    """Split a raw input into (number, unit text or None when no unit was given).

    Accepted forms: ``{"value": 12, "unit": "mm"}``, ``"12 mm"`` and a bare number
    (which the caller only accepts for dimensionless parameters).
    """
    if isinstance(raw, dict):
        unknown = set(raw) - {"value", "unit"}
        if "value" not in raw or unknown:
            raise CalcError(
                errors.INVALID_VALUE,
                'A quantity object must have exactly the keys "value" and "unit"'
                + (f' (input "{param}").' if param else "."),
                hint=f'Example: {{"value": 12, "unit": "{example_unit}"}}',
                details={"param": param} if param else None,
            )
        number = _check_number(raw["value"], param=param)
        unit = raw.get("unit")
        return number, unit
    if isinstance(raw, str):
        match = _NUMBER_THEN_UNIT.match(raw)
        if not match:
            raise CalcError(
                errors.INVALID_VALUE,
                f'Cannot read "{raw[:60]}" as a number followed by a unit' + (f' (input "{param}").' if param else "."),
                hint=(
                    f'"{raw.strip()[:20]}" is a metric thread size, which this input does not take. Give its own value as '
                    f'a number with a unit, for example {{"value": ..., "unit": "{example_unit}"}}.'
                    if threads.looks_like_size(raw)
                    else f'Write it as "12 {example_unit}" or {{"value": 12, "unit": "{example_unit}"}}.'
                ),
                details={"param": param} if param else None,
            )
        number = _check_number(float(match.group(1)), param=param)
        unit_text = match.group(2)
        return number, (unit_text if unit_text else None)
    return _check_number(raw, param=param), None


# Units that count turns per time. Pint measures them in rad/s.
_TURN_RATES = ("revolutions_per_minute", "revolutions_per_second", "turn")


def _convert(number: float, given, target) -> float:
    """Convert between units of the same dimension.

    Pint treats an angle as a pure number, so it reads "1500 1/min" or "25 Hz" as radians per time and
    gives 239 rpm, and it reads 10 rad/s as 10 Hz. A speed in 1/min and every value in Hz counts whole
    turns or cycles (1500 min⁻¹ = 25 Hz = 1500 rpm = 157.08 rad/s). Only 1/s next to rad/s stays
    as it is, because angular frequencies are often written in 1/s.
    """
    ureg = get_ureg()
    if given.dimensionality == {"[time]": -1}:
        radians = [any("radian" in name for name in ureg.get_base_units(unit)[1]._units) for unit in (given, target)]
        cycles = [
            any(name in _TURN_RATES or name.endswith("hertz") for name in unit._units) for unit in (given, target)
        ]
        if radians[0] != radians[1] and any(cycles):
            number *= 2.0 * math.pi if radians[1] else 1.0 / (2.0 * math.pi)
    return float(ureg.Quantity(number, given).to(target).magnitude)


def to_canonical(raw: Any, canonical_unit: str, *, param: str) -> tuple[float, dict[str, Any]]:
    """Convert a raw input to a float in ``canonical_unit``.

    Returns the magnitude and an echo of what was given (for the audit trail).
    Raises ``missing_unit`` for a dimensioned parameter given without a unit (PRD FR-1).
    A bare number is only accepted when the canonical unit is plain ``"1"``: a parameter
    in percent must say so, because 0.2 and 0.2 % differ by a factor of 100.
    """
    number, unit_text = split_quantity(raw, param=param, example_unit=canonical_unit)
    target = _unit(canonical_unit)
    if unit_text is None:
        if not target.dimensionless or _ALIASES.get(canonical_unit, canonical_unit) != DIMENSIONLESS:
            raise CalcError(
                errors.MISSING_UNIT,
                f'Input "{param}" has no unit. Every dimensioned input must carry a unit.',
                hint=f'Write it as {{"value": {number:g}, "unit": "{canonical_unit}"}} '
                f'or "{number:g} {canonical_unit}" (any compatible unit is accepted).',
                details={"param": param, "expected_unit": canonical_unit},
            )
        return number, {"value": number, "unit": DIMENSIONLESS}
    given = _unit(unit_text, param=param)
    if given.dimensionality != target.dimensionality:
        raise CalcError(
            errors.WRONG_DIMENSION,
            f'Input "{param}" was given in "{unit_text}", which is not compatible with "{canonical_unit}".',
            hint=f'Give "{param}" in "{canonical_unit}" or a unit of the same kind.',
            details={"param": param, "given_unit": unit_text, "expected_unit": canonical_unit},
        )
    magnitude = _convert(number, given, target)
    return magnitude, {"value": number, "unit": unit_text.strip()}


def convert(value: float, from_unit: str, to_unit: str, *, param: str | None = None) -> float:
    """Convert a number between two compatible units."""
    number = _check_number(value, param=param)
    source = _unit(from_unit, param=param)
    target = _unit(to_unit, param=param)
    if source.dimensionality != target.dimensionality:
        raise CalcError(
            errors.WRONG_DIMENSION,
            f'Cannot convert "{from_unit}" to "{to_unit}": the units measure different things.',
            hint="Check both units. Dimensions: "
            f'"{from_unit}" is {source.dimensionality or "dimensionless"}, '
            f'"{to_unit}" is {target.dimensionality or "dimensionless"}.',
            details={"from_unit": from_unit, "to_unit": to_unit, **({"param": param} if param else {})},
        )
    return _convert(number, source, target)


def dimensionality(unit: str) -> str:
    """Human-readable dimensionality, for example ``[length]``."""
    dim = _unit(unit).dimensionality
    return str(dim) if dim else "dimensionless"
