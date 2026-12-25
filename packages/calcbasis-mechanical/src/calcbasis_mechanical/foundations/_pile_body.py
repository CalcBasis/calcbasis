"""Strength of the pile itself: buckling length, round sections in bending, crack width (IDs C-68xx)."""

from __future__ import annotations

import itertools
import math

from calcbasis import CalcError

SCOPE = "Follows JGJ 94-2008 with GB/T 50010. Regional codes may set other values."
PIPE_SCOPE = "Follows JGJ/T 406-2017 for prestressed pipe piles."
# characteristic strength in compression and elastic modulus of GB/T 50010, Tables 4.1.3-1 and 4.1.5, MPa
PIPE_CONCRETE = {"C60": (38.5, 36000.0), "C80": (50.2, 38000.0)}
# slenderness l_c/d of a round pile and factor φ, JGJ 94-2008, Table 5.8.4-2
_ROUND = (
    7.0,
    8.5,
    10.5,
    12.0,
    14.0,
    15.5,
    17.0,
    19.0,
    21.0,
    22.5,
    24.0,
    26.0,
    28.0,
    29.5,
    31.0,
    33.0,
    34.5,
    36.5,
    38.0,
    40.0,
    41.5,
    43.0,
)
_PHI = (
    1.00,
    0.98,
    0.95,
    0.92,
    0.87,
    0.81,
    0.75,
    0.70,
    0.65,
    0.60,
    0.56,
    0.52,
    0.48,
    0.44,
    0.40,
    0.36,
    0.32,
    0.29,
    0.26,
    0.23,
    0.21,
    0.19,
)
_LENGTHS = {
    ("pinned", "soil"): (1.0, 0.7),
    ("pinned", "rock"): (0.7, 0.7),
    ("fixed", "soil"): (0.7, 0.5),
    ("fixed", "rock"): (0.5, 0.5),
}


def buckling_length(head: str, base: str, free: float, buried: float, alpha: float) -> float:
    """l_c of JGJ 94-2008, Table 5.8.4-1, in m."""
    short, long = _LENGTHS[head, base]
    limit = 4.0 / alpha
    return short * (free + buried) if buried < limit * (1.0 - 1e-9) else long * (free + limit)


def buckling_factor(ratio: float) -> float | None:
    """φ of a round pile for l_c/d, linear between the values. None above 43."""
    if ratio <= _ROUND[0]:
        return 1.0
    for (x0, x1), (y0, y1) in zip(itertools.pairwise(_ROUND), itertools.pairwise(_PHI), strict=True):
        if ratio <= x1 * (1.0 + 1e-12):
            return y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    return None


def round_section(
    share: float, radius: float, ring: float, steel: float, stress: float, strength: float
) -> tuple[float, float]:
    """Axial force in N and moment in N*mm of GB/T 50010, E.0.4, for the share α of the circle in compression."""
    area = math.pi * radius**2
    pulled = min(max(1.25 - 2.0 * share, 0.0), 1.0)
    turn = math.pi * share
    force = stress * area * (share - math.sin(2.0 * turn) / (2.0 * math.pi)) + (share - pulled) * strength * steel
    moment = 2.0 / 3.0 * stress * area * radius * math.sin(turn) ** 3 / math.pi
    moment += strength * steel * ring * (math.sin(turn) + math.sin(math.pi * pulled)) / math.pi
    return force, moment


def round_moment(
    axial: float, radius: float, ring: float, steel: float, stress: float, strength: float
) -> tuple[float, float] | None:
    """Share α and moment that go with a compression in N. None when the section cannot carry it."""
    if axial > round_section(1.0, radius, ring, steel, stress, strength)[0]:
        return None
    low, high = 0.0, 1.0
    for _ in range(80):
        mid = (low + high) / 2.0
        if round_section(mid, radius, ring, steel, stress, strength)[0] < axial:
            low = mid
        else:
            high = mid
    return high, round_section(high, radius, ring, steel, stress, strength)[1]


def tension_crack(
    force: float, bars: int, diameter: float, cover: float, area: float, tensile: float, modulus: float, bond: float
) -> tuple[float, float, float, float]:
    """Crack width in mm of a member in tension, GB/T 50010, 7.1.2; with steel stress, ρ_te and ψ. Force in N."""
    steel = bars * math.pi * diameter**2 / 4.0
    stress = force / steel
    ratio = max(steel / area, 0.01)
    share = min(max(1.1 - 0.65 * tensile / (ratio * stress), 0.2), 1.0) if stress > 0.0 else 0.2
    reach = 1.9 * min(max(cover, 20.0), 65.0) + 0.08 * diameter / bond / ratio
    return 2.7 * share * stress / modulus * reach, stress, ratio, share


def ring_area(outer: float, inner: float, calc_id: str) -> float:
    if inner >= outer:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the hole is not smaller than the pile.",
            hint="Check the outer and the inner diameter.",
        )
    return math.pi * (outer**2 - inner**2) / 4.0
