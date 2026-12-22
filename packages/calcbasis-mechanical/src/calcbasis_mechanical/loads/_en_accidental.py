"""Sources shared by the accidental, thermal and execution actions to EN 1991-1-5, 1991-1-6 and 1991-1-7."""

from __future__ import annotations

from calcbasis import Source

READ = " Recommended values, read from a public PDF copy; a National Annex may set others."


def _source(title: str, section: str, note: str) -> Source:
    return Source(title=title, publisher="CEN", license_status="method_cited", section=section, note=note + READ)


def en1991_1_5(section: str, note: str) -> Source:
    return _source("EN 1991-1-5:2003, Eurocode 1 — Actions on structures — Thermal actions", section, note)


def en1991_1_6(section: str, note: str) -> Source:
    return _source("EN 1991-1-6:2005, Eurocode 1 — Actions on structures — Actions during execution", section, note)


def en1991_1_7(section: str, note: str) -> Source:
    return _source("EN 1991-1-7:2006, Eurocode 1 — Actions on structures — Accidental actions", section, note)
