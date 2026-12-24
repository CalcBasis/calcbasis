"""Source and limits that the calculations of concrete silos share (GB 50077)."""

from __future__ import annotations

from ..foundations._gb import _LIBRARY, _MOHURD, _read

SCOPE_SILO = "Follows GB 50077-2017. No newer edition was found in December 2026; check before use."
gb50077 = _read(
    "GB 50077-2017, Standard for design of reinforced concrete silos", _MOHURD, 2017, _LIBRARY + "0437e64c09.html"
)
