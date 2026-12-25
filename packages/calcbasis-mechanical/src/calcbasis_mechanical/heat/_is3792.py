"""Indian guide IS 3792:1978 for the heat insulation of non-industrial buildings: source, zones and limits."""

from __future__ import annotations

from calcbasis import Param, Source

ZONES = ("hot_dry", "hot_humid", "warm_humid")
HOT = {
    "roof": {"transmittance": 2.33, "index": 100.0, "time_constant": 20.0, "damping": 75.0},
    "wall": {"transmittance": 2.56, "index": 125.0, "time_constant": 16.0, "damping": 60.0},
}
WARM = {
    "roof": {"transmittance": 2.33, "index": 125.0, "time_constant": 20.0, "damping": 75.0},
    "wall": {"transmittance": 2.91, "index": 175.0, "time_constant": 16.0, "damping": 60.0},
}


def is3792(section: str, note: str) -> Source:
    return Source(
        title="IS 3792:1978 Guide for heat insulation of non-industrial buildings, first revision",
        publisher="Bureau of Indian Standards",
        year=1978,
        license_status="method_cited",
        section=section,
        url="https://law.resource.org/pub/in/bis/S03/is.3792.1978.pdf",
        note=note + " The catalogue of the Bureau lists no later edition and a review in November 2023.",
    )


def sp41(section: str, note: str) -> Source:
    return Source(
        title="SP 41 (S&T):1987 Handbook on functional requirements of buildings, part 2: heat insulation",
        publisher="Bureau of Indian Standards",
        year=1987,
        license_status="method_cited",
        section=section,
        url="https://law.resource.org/pub/in/bis/S03/is.sp.41.1987.pdf",
        note=note,
    )


PART = Param("part", "Roof or exposed wall.", kind="choice", choices=("roof", "wall"))
ZONE = Param(
    "zone",
    "Climatic zone of clause 3.1: hot_dry (hot and arid), hot_humid or warm_humid.",
    kind="choice",
    choices=ZONES,
)


def limits(part: str, zone: str) -> dict[str, float]:
    """Limits of table 2 for a part of the building in a zone."""
    return (WARM if zone == "warm_humid" else HOT)[part]
