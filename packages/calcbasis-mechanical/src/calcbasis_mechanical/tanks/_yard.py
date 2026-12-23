"""Sources and small rules for shop-built tanks, buried tanks and tank yards."""

from __future__ import annotations

from calcbasis import Source

FOOT = 0.3048  # m
INCH = 25.4  # mm
GALLON = 0.003785411784  # m³

UL142_EDITION = (
    "Follows UL 142, 3rd edition of 1968 with its changes up to 1971. Newer editions were not read; compare with the "
    "edition that applies to your tank."
)
CFR_NOTE = (
    "Follows the rule of the United States for workplaces. Fire codes such as NFPA 30 or your national code can ask "
    "for more."
)


def ul142(section: str, note: str) -> Source:
    return Source(
        title="UL 142, Steel Aboveground Tanks for Flammable and Combustible Liquids, 3rd edition, May 1968",
        publisher="Underwriters Laboratories",
        license_status="method_cited",
        year=1968,
        section=section,
        url="https://law.resource.org/pub/us/cfr/ibr/006/ul.142.1968.pdf",
        note=f"{note} Read in the copy that US federal regulations incorporate by reference (29 CFR 1910.106).",
    )


def cfr1910(section: str, note: str) -> Source:
    return Source(
        title="29 CFR 1910.106, Flammable liquids",
        publisher="Occupational Safety and Health Administration, United States",
        license_status="public_domain",
        section=section,
        url="https://www.law.cornell.edu/cfr/text/29/1910.106",
        note=note,
    )
