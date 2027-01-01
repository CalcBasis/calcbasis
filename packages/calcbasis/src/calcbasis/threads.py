"""Metric thread sizes: "M12" and "M12x1.5" as another way to write a nominal diameter and a pitch.

An input opts in with ``Param(metric_thread=True)``. Only the nominal diameter of a bolt, screw, threaded rod
or tapped hole may do so: for any other length (a hole, a washer, a bolt circle) "M12" does not say what the
length is, and it stays refused.
"""

from __future__ import annotations

import math
import re
from typing import Any

from . import errors
from .errors import CalcError

# ISO 261 coarse-pitch series: nominal diameter (mm) -> pitch (mm).
# Thread designations are facts; the values are restated here, not copied as a table layout.
ISO_COARSE_PITCH_MM: dict[float, float] = {
    1.0: 0.25, 1.2: 0.25, 1.4: 0.3, 1.6: 0.35, 1.8: 0.35, 2.0: 0.4, 2.5: 0.45,
    3.0: 0.5, 3.5: 0.6, 4.0: 0.7, 5.0: 0.8, 6.0: 1.0, 7.0: 1.0, 8.0: 1.25,
    10.0: 1.5, 12.0: 1.75, 14.0: 2.0, 16.0: 2.0, 18.0: 2.5, 20.0: 2.5, 22.0: 2.5,
    24.0: 3.0, 27.0: 3.0, 30.0: 3.5, 33.0: 3.5, 36.0: 4.0, 39.0: 4.0, 42.0: 4.5,
    45.0: 4.5, 48.0: 5.0, 52.0: 5.0, 56.0: 5.5, 60.0: 5.5, 64.0: 6.0,
}  # fmt: skip

UNIT = "mm"
# No ISO metric thread is coarser than this share of its diameter; "M12x50" is a bolt with its length.
_MAX_PITCH_SHARE = 0.3

_LOOKS_LIKE = re.compile(r"^\s*M\s*\d", re.IGNORECASE)
_SIZE = re.compile(r"^\s*M\s*(\d+(?:\.\d+)?)\s*(?:[x×*]\s*(\d+(?:\.\d+)?)\s*)?$", re.IGNORECASE)


def looks_like_size(raw: Any) -> bool:
    """Whether the text starts like a metric thread size: an M and a number."""
    return isinstance(raw, str) and bool(_LOOKS_LIKE.match(raw))


def find_size(raw: Any, *, param: str) -> str | None:
    """The thread size in a raw input, given as "M12" or as the value of a quantity object; else None."""
    if looks_like_size(raw):
        return raw.strip()
    if not isinstance(raw, dict) or set(raw) - {"value", "unit"} or not looks_like_size(raw.get("value")):
        return None
    text, unit = raw["value"].strip(), raw.get("unit")
    if unit is not None and (not isinstance(unit, str) or unit.strip() not in ("", UNIT)):
        raise CalcError(
            errors.INVALID_VALUE,
            f'Input "{param}": the thread size "{text}" is in {UNIT}, but the unit given is "{unit}".',
            hint=f'Write the thread size alone, as "{text}".',
            details={"param": param},
        )
    return text


def parse_size(text: str, *, param: str) -> tuple[float, float | None]:
    """Nominal diameter and pitch in mm of "M12x1.5"; the pitch is None for "M12"."""
    match = _SIZE.match(text)
    if not match:
        raise CalcError(
            errors.INVALID_VALUE,
            f'Cannot read "{text[:60]}" as a metric thread size (input "{param}").',
            hint='Write only the size, as "M12", or "M12x1.5" with the pitch in mm. Leave out the length, the '
            "tolerance class and the strength class.",
            details={"param": param},
        )
    diameter = float(match.group(1))
    if match.group(2) is None:
        return diameter, None
    pitch = float(match.group(2))
    if not 0.0 < pitch <= _MAX_PITCH_SHARE * diameter:
        raise CalcError(
            errors.INVALID_VALUE,
            f'Input "{param}": the number after the x in "{text}" is the pitch, and no M{diameter:g} thread has a '
            f"pitch of {pitch:g} mm.",
            hint=f'Write "M{diameter:g}" for the coarse thread. The length of a bolt does not belong to the thread size.',
            details={"param": param},
        )
    return diameter, pitch


def coarse_pitch(diameter_mm: float) -> float | None:
    """ISO coarse pitch in mm, or None if the diameter is not in the series."""
    for size, pitch in ISO_COARSE_PITCH_MM.items():
        if math.isclose(diameter_mm, size, rel_tol=0.0, abs_tol=1e-9):
            return pitch
    return None
