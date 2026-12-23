"""Plates in compression to GB 50429-2007, 5.2: limits, plate buckling factor and effective thickness."""

from __future__ import annotations

from math import pi, sqrt

from ._gb50429 import INTERNAL, OUTSTAND, POISSON, YOUNG, choice, positive

HELD = ("supported", "middle_stiffened")  # both edges held: k_0 = 4
FREE = ("outstand", "edge_stiffened")  # one edge held: k_0 = 0.425
# Table 5.2.3: (α_1, α_2) by hardening, not welded and welded.
HELD_FACTORS = {"weak": ((1.0, 1.0), (0.9, 0.9)), "strong": ((0.9, 0.9), (0.8, 0.7))}
FREE_FACTORS = {"weak": ((0.96, 1.0), (0.9, 0.9)), "strong": ((0.9, 0.9), (0.77, 0.68))}

PLATE = choice(
    "plate",
    "How the edges are held: both edges, both edges with ribs between them, one edge, or one edge and a lip.",
    "supported",
    "middle_stiffened",
    "outstand",
    "edge_stiffened",
)
WELDED = choice("welded", "yes if the plate has a weld with a heat-affected zone.", "no", "yes")
WIDTH = positive("width", "Flat width of the plate, without the corners and the plates next to it.", "mm", "b")
THICKNESS = positive("thickness", "Thickness of the plate.", "mm", "t")
STIFFENER = positive(
    "stiffener_factor",
    "Factor for ribs or a lip, 5.2.6.",
    "1",
    "η_s",
    default=1.0,
    hard_min=1.0,
    hard_min_exclusive=False,
    default_reason="Plate without ribs; on the safe side with ribs.",
)
BUCKLING = positive(
    "buckling_factor",
    "Plate buckling factor for uneven stress (A-1602); k_0 for even compression if left out.",
    "1",
    "k",
    required=False,
)


def base_factor(plate: str) -> float:
    return 4.0 if plate in HELD else 0.425


def limit(plate, hardening, welded, proof, stiffener, factor):
    """Largest b/t that is fully effective, table 5.2.1-1."""
    table = INTERNAL if plate in HELD else OUTSTAND
    return table[hardening][welded == "yes"] * sqrt(240.0 / proof) * sqrt(stiffener * factor / base_factor(plate))


def critical(factor, ratio):
    return factor * pi**2 * YOUNG / (12.0 * (1.0 - POISSON**2) * ratio**2)


def stress_factor(plate: str, held_edge_peak: bool, psi: float) -> float | None:
    """k of 5.2.5; None where the code gives no value."""
    if plate == "supported":
        if psi > 0.0:
            return 8.2 / (psi + 1.05)
        if psi >= -1.0:
            return 7.81 - 6.29 * psi + 9.78 * psi**2
        return 5.98 * (1.0 - psi) ** 2
    if psi < -1.0:
        return None
    if not held_edge_peak:
        return 0.425
    return 0.578 / (psi + 0.34) if psi > 0.0 else 1.7 - 5.0 * psi + 17.1 * psi**2
