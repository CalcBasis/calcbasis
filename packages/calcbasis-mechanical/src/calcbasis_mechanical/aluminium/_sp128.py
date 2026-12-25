"""Shared parts of the calculations to the Russian code SP 128.13330.2016 for aluminium structures."""

from __future__ import annotations

from math import sqrt

from calcbasis import Source

from ._en1999 import positive

SP_YOUNG = 7.0e4  # N/mm2, annex B, −40 to 50 °C
SP_NOTE = (
    "Follows SP 128.13330.2016. Amendment 1, in force since 30 August 2024, has new strength tables, a new table 33 and a "
    "new annex on φ_b. Take the design strengths from the amended text."
)


def sp128(section: str, note: str) -> Source:
    return Source(
        title="SP 128.13330.2016, Aluminium structures (updated edition of SNiP 2.03.06-85)",
        publisher="Minstroy of Russia",
        license_status="method_cited",
        section=section,
        note=note + " Method cited; text not reproduced. Read from page images of a public online copy on 2026-12-25; "
        "the changes of amendment 1 were read as text.",
    )


STRENGTH = positive("design_strength", "Design strength R of the metal, table 3 of the code.", "MPa", "R")
WORKING = positive(
    "working_factor",
    "Working condition factor γ_c, table 6 (A-1008).",
    "1",
    "γ_c",
    hard_max=1.0,
    default=1.0,
    default_reason="The code takes 1.0 for all members that table 6 does not name.",
)


def relative(strength):
    """sqrt(R/E), which turns a slenderness into the relative one."""
    return sqrt(strength / SP_YOUNG)
