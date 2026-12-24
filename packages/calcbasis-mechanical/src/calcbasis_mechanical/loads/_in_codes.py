"""Shared sources and warnings of the calculations to Indian standards."""

from calcbasis import Source


def indian(title: str, section: str, note: str, year: int | None = None, url: str | None = None) -> Source:
    return Source(
        title=title,
        publisher="Bureau of Indian Standards",
        license_status="method_cited",
        year=year,
        section=section,
        url=url,
        note=note + " Read from the full text published by Public Resource (public.resource.org).",
    )
