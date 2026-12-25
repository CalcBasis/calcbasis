"""Shared parts of the fatigue rules of the US Specification for Aluminum Structures of 1994. The section was read from
report SSC-410, which reprints it with permission."""

from __future__ import annotations

from calcbasis import Source

from ._en1999 import positive

ADM94_NOTE = (
    "Follows the US fatigue rules of 1994. The specification has had several later editions, now 2026. Use the result for "
    "reference only and check it against the edition that your project names."
)
# Table 4.8.1-1: A in MPa, m, constant amplitude fatigue limit in MPa
CATEGORIES = {
    "A": (665.0, 6.85, 70.0),
    "B": (900.0, 4.84, 37.0),
    "C": (1920.0, 3.64, 28.0),
    "D": (1080.0, 3.73, 17.0),
    "E": (1100.0, 3.45, 13.0),
    "F": (1200.0, 3.42, 13.0),
}
FEWEST, KNEE = 1.0e5, 5.0e6  # cycles where the allowable range stops rising and falling

CYCLES = positive("cycles", "Number of stress cycles in the life of the structure.", "1", "N")


def strength(category, cycles):
    first, slope, _ = CATEGORIES[category]
    return first * cycles ** (-1.0 / slope)


def life(category, stress):
    first, slope, _ = CATEGORIES[category]
    return (first / stress) ** slope


def adm1994(section, note):
    return Source(
        title="Aluminum Design Manual 1994, Specification for Aluminum Structures, section 4.8 Fatigue, as reprinted in "
        "SSC-410 (Fatigue of Aluminum Structural Weldments, appendix B)",
        publisher="The Aluminum Association; Ship Structure Committee",
        url="https://rosap.ntl.bts.gov/view/dot/42254/dot_42254_DS1.pdf",
        license_status="method_cited",
        section=section,
        note=note + " Method cited; text not reproduced. Read online on 2026-12-25.",
    )
