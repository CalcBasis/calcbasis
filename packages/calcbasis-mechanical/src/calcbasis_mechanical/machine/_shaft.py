"""Shared source, inputs and section properties of the shaft calculations (M-20xx)."""

from __future__ import annotations

import math

from calcbasis import Check, Param, Source

NASA_URL = "https://ntrs.nasa.gov/citations/19840018973"


def nasa_rp1123(section: str, note: str) -> Source:
    return Source(
        title="Loewenthal, S. H., Design of Power-Transmitting Shafts, NASA Reference Publication 1123",
        publisher="NASA",
        year=1984,
        license_status="public_domain",
        section=section,
        url=NASA_URL,
        note=note,
    )


OUTER_DIAMETER = Param(
    "outer_diameter",
    "Outside diameter of the shaft at the section checked.",
    unit="mm",
    symbol="d",
    hard_min=0.0,
    hard_min_exclusive=True,
)
INNER_DIAMETER = Param(
    "inner_diameter",
    "Bore of a hollow shaft.",
    unit="mm",
    symbol="d_i",
    default=0.0,
    default_reason="solid shaft",
    hard_min=0.0,
)
BORE_CHECK = Check(
    "bore_smaller_than_shaft",
    "hard",
    "The bore must be smaller than the outside diameter (d_i < d).",
    lambda v: v["inner_diameter"] < v["outer_diameter"],
)


def section(d: float, ratio: float) -> tuple[float, float]:
    """(polar second moment mm⁴, polar section modulus mm³) of a round shaft with bore ratio d_i/d."""
    polar = math.pi * d**4 / 32.0 * (1.0 - ratio**4)
    return polar, 2.0 * polar / d
