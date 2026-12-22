"""Shared source and classes of the rope calculations by ISO 4308-1 (M-6401, M-6402)."""

from __future__ import annotations

from calcbasis import Param, Source

ISO_4308 = Source(
    title="ISO 4308-1:2003, Cranes and lifting appliances — Selection of wire ropes — Part 1: General",
    publisher="ISO, 2003",
    license_status="cite_only",
    section="tables 1 to 3 and annex B",
    url="https://dgcrane.com/wp-content/uploads/2023/09/ISO-04308-1-2003.pdf",
    note="Read for the rope diameter, the least breaking force and the factors by class of mechanism. The later "
    "ISO 16625 on the same subject was not read.",
)
CLASSES = ("M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8")
MECHANISM = Param("mechanism_class", "Class of the mechanism by ISO 4301-1.", kind="choice", choices=CLASSES)
