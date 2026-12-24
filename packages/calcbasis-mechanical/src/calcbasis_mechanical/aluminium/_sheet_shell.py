"""Shared parts of the calculations for aluminium sheeting (EN 1999-1-4), shells (EN 1999-1-5) and curtain walls.
Factors and small tables were read from the page images of public online copies."""

from __future__ import annotations

from math import sqrt

from calcbasis import Source

from ._en1999 import EPS, choice, outside, reduction

SHEET_NOTE = (
    "Based on EN 1999-1-4:2007 with amendment A1:2011. A second generation of the Eurocodes exists, and national annexes "
    "may change the partial factors. Check which edition applies to your project."
)
SHELL_NOTE = (
    "Based on EN 1999-1-5:2007. A second generation of the Eurocodes exists, and national annexes may change the "
    "partial factors. Check which edition applies to your project."
)
FACADE_NOTE = (
    "Based on JGJ 102-2003. Its clauses on the least wall thickness and on b/t were replaced by GB 55031-2022 in 2023 "
    "and are not checked here."
)

CYLINDER_CLASS = {
    # load: ({buckling class: (squash limit, alloy factor)}, {(tolerance, class): upper limit of the weld effect})
    "axial": (
        {"A": (0.20, 0.35), "B": (0.10, 0.20)},
        {"1": (0.8, 0.7), "2": (1.0, 0.9), "3": (1.2, 1.1), "4": (1.3, 1.2)},
    ),
    "hoop": ({"A": (0.30, 0.55), "B": (0.20, 0.70)}, {"1": (1.2, 1.1), "2": (1.3, 1.2), "3": (1.4, 1.3)}),
    "shear": ({"A": (0.50, 0.30), "B": (0.40, 0.40)}, {"1": (1.4, 1.3), "2": (1.5, 1.4), "3": (1.6, 1.5)}),
}  # tables A.4, A.8, A.11 and 6.5
REFERENCE = {"1": 0.50, "2": 0.65, "3": 0.75, "4": 0.75}  # tables A.7 and A.10
QUALITY = {"1": 16.0, "2": 25.0, "3": 40.0}  # table A.3; class 4: 60 or 50

TOLERANCE = choice(
    "tolerance_class", "Tolerance class of the shell to EN 1090-3; 4 is the most exact.", "1", "2", "3", "4"
)


def imperfection(load, buckling_class, tolerance, slenderness, proof=None, clamped=False):
    """Factor alpha for dents and factor chi of the perfect shell (6.14), (A.6), (A.12), (A.19)."""
    plateau, alloy = CYLINDER_CLASS[load][0][buckling_class]
    beyond = max(0.0, slenderness - plateau)
    if load == "axial":
        quality = QUALITY.get(tolerance) or (60.0 if clamped else 50.0)
        dent = 1.0 / (1.0 + 2.60 * (sqrt(0.6 * 70000.0 / proof) * beyond / quality) ** 1.44)
    else:
        base = REFERENCE[tolerance]
        dent = 1.0 / (1.0 + 0.2 * (1.0 - base) * beyond / base**2)
    return dent, reduction(slenderness, alloy, plateau)


def weld_factor(calc_id, load, buckling_class, tolerance, slenderness, proof_factor, floor):
    """rho_w of (6.27) for welds across the compression."""
    limits = CYLINDER_CLASS[load][1].get(tolerance)
    if limits is None:
        raise outside(
            calc_id, "table 6.5 has no value for tolerance class 4 here.", "Use class 3 for the check of the welds."
        )
    plateau = CYLINDER_CLASS[load][0][buckling_class][0]
    upper = limits[0 if buckling_class == "A" else 1]
    end = min(upper, plateau + 1.39 * (1.0 - proof_factor) * (upper - plateau))
    if slenderness <= plateau * (1.0 + EPS):
        return floor
    if slenderness >= end:
        return 1.0
    return floor + (1.0 - floor) * (slenderness - plateau) / (end - plateau)


def _source(title, publisher, section, note, tail) -> Source:
    return Source(
        title=title, publisher=publisher, license_status="method_cited", section=section, note=f"{note} {tail}"
    )


def en1999_4(section: str, note: str) -> Source:
    return _source(
        "EN 1999-1-4:2007+A1:2011, Eurocode 9: Design of aluminium structures, cold-formed structural sheeting",
        "CEN",
        section,
        note,
        "Method cited; text not reproduced. Read from page images of a public online copy on 2026-12-23.",
    )


def en1999_5(section: str, note: str) -> Source:
    return _source(
        "EN 1999-1-5:2007, Eurocode 9: Design of aluminium structures, shell structures",
        "CEN",
        section,
        note,
        "Method cited; text not reproduced. Read from page images of a public online copy on 2026-12-23.",
    )


def JGJ(section: str, note: str) -> Source:  # noqa: N802
    return _source(
        "JGJ 102-2003, Technical code for glass curtain wall engineering (玻璃幕墙工程技术规范)",
        "Ministry of Construction of China",
        section,
        note,
        "Method cited; text not reproduced. Read from a public online copy on 2026-12-23.",
    )


def mechanics(title: str, note: str) -> Source:
    return Source(title=title, license_status="own_derivation", note=note)
