"""Shared source of the O-ring calculations M-8203 and M-8205."""

from __future__ import annotations

from calcbasis import Source


def eriks(section: str, note: str) -> Source:
    return Source(
        title="Technical Handbook O-rings, chapter 12: O-ring Gland Design",
        publisher="ERIKS",
        license_status="method_cited",
        section=section,
        url="https://o-ring.info/en/o-ring/Oring-Handbook/ERIKS_SealingElements_TechnicalHandbook_O-rings_GlandDesignInformation.pdf",
        note=note,
    )
