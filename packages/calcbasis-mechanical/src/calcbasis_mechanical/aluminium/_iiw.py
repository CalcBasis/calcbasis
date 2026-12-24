"""Shared parts of the aluminium fatigue calculations to the IIW recommendations of 2008."""

from __future__ import annotations

from calcbasis import Source

REFERENCE = 2.0e6  # cycles that belong to the FAT class
IIW_NOTE = (
    "Follows the IIW document of December 2008. The current text is the third edition of 2024. It was not compared."
)


def iiw(section: str, note: str) -> Source:
    return Source(
        title="Recommendations for Fatigue Design of Welded Joints and Components (A. Hobbacher), IIW document "
        "IIW-1823-07, December 2008",
        publisher="International Institute of Welding",
        url="https://svv.cz/files/IIW182307FatigueRecomm20121017.pdf",
        license_status="method_cited",
        section=section,
        note=note + " Method cited; text not reproduced. Read in a public online copy on 2026-12-24.",
    )


def knee_strength(fat, slope, knee):
    return fat * (REFERENCE / knee) ** (1.0 / slope)


class SN:
    """Curve with one knee; beyond is the slope after the knee."""

    def __init__(self, fat, slope, knee, beyond):
        self.fat, self.slope, self.knee, self.beyond = fat, slope, knee, beyond
        self.limit = knee_strength(fat, slope, knee)

    def life(self, stress):
        if stress >= self.limit:
            return REFERENCE * (self.fat / stress) ** self.slope
        return self.knee * (self.limit / stress) ** self.beyond

    def strength(self, cycles):
        if cycles <= self.knee:
            return self.fat * (REFERENCE / cycles) ** (1.0 / self.slope)
        return self.limit * (self.knee / cycles) ** (1.0 / self.beyond)
