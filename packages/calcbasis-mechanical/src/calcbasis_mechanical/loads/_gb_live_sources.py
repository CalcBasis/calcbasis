"""Sources shared by the GB live-load calculations (L-12xx)."""

from __future__ import annotations

from calcbasis import Source


def gb55001(section: str, note: str) -> Source:
    return Source(
        title="GB 55001-2021, General code for engineering structures",
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        section=section,
        note=note + " Read from a public full-text copy with commentary (yuanlin8.com building code library).",
    )


def gb50009(section: str, note: str) -> Source:
    return Source(
        title="GB 50009-2012, Load code for the design of building structures",
        publisher="Ministry of Housing and Urban-Rural Development of the PRC",
        license_status="method_cited",
        section=section,
        note=note + " Read from a public full-text copy (yuanlin8.com building code library).",
    )
