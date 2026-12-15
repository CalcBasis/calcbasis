"""Sources shared by the EN 1993-1-8 bolted connection calculations of the 4xx range."""

from __future__ import annotations

from calcbasis import Source

EN_1993_1_8_2005 = Source(
    title="EN 1993-1-8:2005 Eurocode 3: Design of steel structures, part 1-8: Design of joints, section 3 "
    "(bolted connections)",
    publisher="CEN",
    year=2005,
    license_status="method_cited",
    note="Formulas restated in our own words; no text or table of the standard is reproduced. Written from "
    "the 2005 edition as widely taught; clause numbers are those of that edition and were not compared with "
    "the 2024 edition (EN 1993-1-8:2024), which renumbers section 3.",
)
EN_1993_1_1_2005 = Source(
    title="EN 1993-1-1:2005 Eurocode 3: Design of steel structures, part 1-1: General rules, 6.2.2.2 net area",
    publisher="CEN",
    year=2005,
    license_status="method_cited",
    note="Rule for staggered holes restated in our own words.",
)
