"""Source and limits that the calculations of concrete shells share (JGJ 22)."""

from __future__ import annotations

from ..foundations._gb import _LIBRARY, _MOHURD, _read

SCOPE_SHELL = "Follows JGJ 22-2012. No newer edition was found in December 2026; check before use."
jgj22 = _read(
    "JGJ 22-2012, Specification for design of reinforced concrete shell structures",
    _MOHURD,
    2012,
    _LIBRARY + "247bbd513c.html",
)
