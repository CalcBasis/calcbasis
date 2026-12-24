"""Rules of JGJ/T 268 that the calculations of cast-in-place hollow floors share."""

from __future__ import annotations

import math

from calcbasis import CalcError

from ..foundations._gb import _LIBRARY, _MOHURD, _read
from ._shaped import between

SCOPE_VOIDED = "Follows JGJ/T 268-2012. No newer edition was found in December 2026; check before use."
jgj268 = _read(
    "JGJ/T 268-2012, Technical specification for cast-in-situ concrete hollow floor structure",
    _MOHURD,
    2012,
    _LIBRARY + "975d974fc9.html",
)
# k of Table 4.2.2 over D/h
ACROSS = (
    (0.45, 0.97),
    (0.50, 0.96),
    (0.55, 0.95),
    (0.60, 0.93),
    (0.65, 0.90),
    (0.70, 0.87),
    (0.75, 0.82),
    (0.80, 0.77),
)


def tube_unit(calc_id: str, height: float, diameter: float, rib: float) -> tuple[float, float, float, float]:
    """Width, area along the tubes, inertia along the tubes and factor k of one tube with its rib (4.2.2)."""
    share = diameter / height
    if not 0.45 * (1.0 - 1e-9) <= share <= 0.80 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the tube takes {share:.3g} of the slab thickness. Table 4.2.2 goes from 0.45 to 0.80.",
            hint="Change the tube or the thickness of the slab.",
        )
    width = diameter + rib
    area = width * height - math.pi * diameter**2 / 4.0
    inertia = width * height**3 / 12.0 - math.pi * diameter**4 / 64.0
    return width, area, inertia, between(ACROSS, share)
