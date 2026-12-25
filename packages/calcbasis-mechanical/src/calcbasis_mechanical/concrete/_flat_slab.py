"""Source and rules that the calculations of flat slabs to GB/T 50130 share."""

from __future__ import annotations

from calcbasis import CalcError, Param

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative

__all__ = ["LOADS", "SCOPE_LIFT", "SHIFT", "design_loads", "gb50130"]

SCOPE_LIFT = "Follows GB/T 50130-2018, which is written for lift slabs on columns in a rectangular grid. No newer edition was found in December 2026; check before use."
gb50130 = _read(
    "GB/T 50130-2018, Technical standard for concrete lift-slab structures",
    _MOHURD,
    2018,
    _LIBRARY + "29c02dd032.html",
)
LOADS = (
    not_negative("dead_load", "Characteristic dead load, with the slab itself.", "kPa", "g_k"),
    not_negative("live_load", "Characteristic live load, spread evenly.", "kPa", "q_k"),
)
SHIFT = Param(
    "shift",
    "Whether to move 10 % of the moment of the column strip at the supports into the middle strip, as the standard allows.",
    kind="choice",
    choices=("no", "yes"),
    default="no",
    default_reason="the shares of the table",
)


def design_loads(v: dict, calc_id: str) -> tuple[float, float]:
    """Dead and live load with their factors in kPa."""
    dead, live = v["dead_factor"] * v["dead_load"], v["live_factor"] * v["live_load"]
    if dead + live <= 0.0:
        raise CalcError("invalid_value", f"{calc_id}: the slab has no load.", hint="Enter dead_load or live_load.")
    return dead, live
