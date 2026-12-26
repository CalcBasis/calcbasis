"""Shared pieces of the calculations to the 2015 NEHRP Provisions."""

from calcbasis import Source


def provisions(section: str, note: str) -> Source:
    return Source(
        title="NEHRP Recommended Seismic Provisions for New Buildings and Other Structures, 2015 edition (FEMA P-1050)",
        publisher="Federal Emergency Management Agency; Building Seismic Safety Council",
        license_status="public_domain",
        year=2015,
        section=section,
        note=note,
    )


def interpolate(levels: tuple[float, ...], row: tuple[float, ...], x: float) -> float:
    """Straight line between the columns, constant outside them."""
    if x <= levels[0]:
        return row[0]
    points = list(zip(levels, row, strict=True))
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return row[-1]
