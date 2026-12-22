"""Shared sources and warnings of the calculations to Indian standards."""

from calcbasis import Source


def indian(title: str, section: str, note: str) -> Source:
    return Source(
        title=title,
        publisher="Bureau of Indian Standards",
        license_status="method_cited",
        section=section,
        note=note + " Read from the full text published by Public Resource (law.resource.org).",
    )


def warn_edition(ctx, code: str) -> None:
    ctx.warn(
        "edition",
        f"The result follows {code}. Check which edition is in force for the project; coefficients differ between editions.",
    )
