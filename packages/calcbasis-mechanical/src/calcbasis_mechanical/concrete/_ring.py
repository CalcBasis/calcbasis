"""Ring-shaped section with bars spread evenly around, to GB/T 50010, E.0.3 and E.0.4."""

from __future__ import annotations

import math
from dataclasses import dataclass

from calcbasis import CalcError

from ..foundations._concrete import CONCRETE, STEEL, stress_block
from ..foundations._gb import positive

RING = (
    positive("outer_radius", "Outer radius.", "mm", "r_2"),
    positive("inner_radius", "Inner radius.", "mm", "r_1"),
    positive("bar_radius", "Radius of the circle through the centres of the bars.", "mm", "r_s"),
    positive("bar_area", "Area of all bars along the member. At least 6 bars, spread evenly.", "mm**2", "A_s"),
)


@dataclass(frozen=True)
class Ring:
    """Moments in N·mm, the area in mm²."""

    concrete: float
    bars: float
    pressed: float
    pulled: float
    area: float
    ring: bool


def ring_area(v: dict, calc_id: str) -> float:
    """Area of the ring in mm² after a check of its sizes."""
    outer, inner = v["outer_radius"], v["inner_radius"]
    if not inner < v["bar_radius"] < outer:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the bars must lie inside the wall of the ring.",
            hint="inner_radius < bar_radius < outer_radius.",
        )
    if inner < 0.5 * outer * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the hole is too small for this rule.",
            hint="The inner radius must be at least half of the outer one. Else use C-6803 for a full round section.",
        )
    return math.pi * (outer**2 - inner**2)


def ring_strength(v: dict, force: float, calc_id: str) -> Ring:
    """Bending strength together with an axial compression in N."""
    area = ring_area(v, calc_id)
    outer, inner = v["outer_radius"], v["inner_radius"]
    top = stress_block(v["concrete"])[0] * CONCRETE[v["concrete"]][0]
    pull = STEEL[v["steel"]][1] * v["bar_area"]
    if force > top * area + pull:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the force alone is above the strength of {(top * area + pull) / 1000.0:.4g} kN.",
            hint="Use a larger section, stronger concrete or more bars.",
        )
    share = (force + pull) / (top * area + 2.5 * pull)
    if share > 2.0 / 3.0:
        share = force / (top * area + pull)
    pulled = max(1.0 - 1.5 * share, 0.0)
    ring = share >= math.acos(2.0 * inner / (inner + outer)) / math.pi
    if ring:
        push = top * area * (inner + outer) * math.sin(math.pi * share) / (2.0 * math.pi)
    else:
        whole = math.pi * outer**2
        low, high = 0.0, 1.0
        for _ in range(200):
            share = (low + high) / 2.0
            pressed = top * whole * (share - math.sin(2.0 * math.pi * share) / (2.0 * math.pi))
            if pressed + (share - min(max(1.25 - 2.0 * share, 0.0), 1.0)) * pull < force:
                low = share
            else:
                high = share
        pulled = min(max(1.25 - 2.0 * share, 0.0), 1.0)
        push = 2.0 / 3.0 * top * whole * outer * math.sin(math.pi * share) ** 3 / math.pi
    bars = pull * v["bar_radius"] * (math.sin(math.pi * share) + math.sin(math.pi * pulled)) / math.pi
    return Ring(push, bars, share, pulled, area, ring)
