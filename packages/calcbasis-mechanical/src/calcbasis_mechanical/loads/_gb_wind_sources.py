"""Shared source of the GB 50009 wind and temperature clauses."""

from calcbasis import Source


def gb50009(section: str, note: str) -> Source:
    return Source(
        title="GB 50009-2012, Load code for the design of building structures",
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        section=section,
        note=note + " Read from the text and formula images of a public full-text copy (yuanlin8.com).",
    )
