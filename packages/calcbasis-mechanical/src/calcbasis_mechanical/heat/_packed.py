"""Beds of particles with gas flowing through: source and shared inputs."""

from __future__ import annotations

from calcbasis import Param, Source

from ._common import positive


def bed_report(section: str, note: str) -> Source:
    return Source(
        title="Heat-transfer characteristics of flowing and stationary particle-bed-type fusion-reactor blankets, "
        "UCRL-15521 volume 2",
        publisher="R. E. Nietert and S. I. Abdel-Khalik, University of Wisconsin, for Lawrence Livermore National "
        "Laboratory",
        year=1983,
        license_status="method_cited",
        section=section,
        url="https://www.osti.gov/servlets/purl/6231307",
        note=note,
    )


PARTICLE = positive(
    "particle_diameter",
    "Diameter of the particles; for other shapes that of a sphere of the same surface.",
    "mm",
    "d_p",
)
VOID = Param(
    "void_fraction",
    "Share of the bed that is not filled by particles.",
    unit="1",
    symbol="ε",
    hard_min=0.2,
    hard_max=0.7,
)
