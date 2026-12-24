"""Post-installed anchors to JGJ 145-2013: factors and the area of a breakout cone (IDs C-870x)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

SCOPE = "Follows JGJ 145-2013. Values from the approval of the anchor come first; the formulas here are for when it has none."
# seismic factor in tension and in shear (Table 4.3.9), critical edge distance for splitting over the depth (6.1.11, 6.2.14)
ANCHORS = {
    "undercut": (0.8, 0.7, 2.0),
    "expansion": (0.7, 0.6, 3.0),
    "bonded_cone": (0.8, 0.7, 2.0),
    "bonded": (0.7, 0.6, 2.0),
}
# partial factors of Table 4.3.10
PARTIAL = {
    "structural": {"cone": 3.0, "edge": 2.5, "split": 3.0, "pryout": 2.5, "bond": 3.0, "steel": 1.3},
    "non_structural": {"cone": 1.8, "edge": 1.5, "split": 1.8, "pryout": 1.5, "bond": 1.8, "steel": 1.2},
}
ANCHOR = Param(
    "anchor_type",
    "Kind of anchor. undercut and expansion are mechanical. bonded_cone: bonded anchor with cones on the rod that the maker sells as torque controlled. bonded: ordinary threaded rod in resin.",
    kind="choice",
    choices=tuple(ANCHORS),
)
MEMBER = Param(
    "member",
    "What the anchor holds: a structural or a non-structural member.",
    kind="choice",
    choices=("structural", "non_structural"),
    default="structural",
    default_reason="the larger partial factors",
)
SEISMIC = Param(
    "seismic",
    "Load case with earthquake: the resistances are then reduced (Table 4.3.9).",
    kind="choice",
    choices=("no", "yes"),
    default="no",
    default_reason="a load case without earthquake",
)
CRACKED = Param(
    "concrete_state",
    "Concrete around the anchor in service. Take cracked unless its stress stays in compression, with 3 MPa of tension added for shrinkage and temperature (5.1.3).",
    kind="choice",
    choices=("cracked", "uncracked"),
    default="cracked",
    default_reason="the lower resistance",
)


def usable_strength(cube: float, calc_id: str) -> float:
    """Cube strength for the formulas: 5 % less from 45 to 60 MPa (6.1.3)."""
    if not 20.0 - 1e-9 <= cube <= 60.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the standard covers concrete from C20 to C60.",
            hint="cube_strength is the characteristic strength of 150 mm cubes, the number after C in the grade.",
        )
    return cube * (0.95 if cube >= 45.0 - 1e-9 else 1.0)


def count(value: float, name: str, spacing: float | None, calc_id: str) -> int:
    if (value > 1.0) != (spacing is not None):
        raise CalcError(
            "missing_input" if value > 1.0 else "invalid_value",
            f"{calc_id}: {name} and its spacing do not match.",
            hint="More than one anchor in a direction needs the spacing, a single one has none.",
        )
    return round(value)


def span(low: float | None, spacing: float | None, number: int, high: float | None, reach: float) -> float:
    """Length of the breakout area in one direction; an anchor reaches reach far, less at an edge."""
    ends = sum(reach if edge is None else min(edge, reach) for edge in (low, high))
    return ends + (number - 1) * min(spacing or 0.0, 2.0 * reach)


def cone(critical: float, sides, eccentricities) -> tuple[float, float]:
    """Area of the group over the area of one anchor times the factors for the edge and for the load off the centre."""
    reach = critical / 2.0
    share = math.prod(span(low, s, n, high, reach) for low, s, n, high in sides) / critical**2
    edges = [e for low, _, _, high in sides for e in (low, high) if e is not None]
    side = min(1.0, 0.7 + 0.3 * min(edges) / reach) if edges else 1.0
    return share, side * math.prod(1.0 / (1.0 + 2.0 * e / critical) for e in eccentricities)


def narrow_depth(depth: float, critical: float, sides) -> float:
    """Reduced depth of anchors with three or four near edges (6.1.9, 6.2.12)."""
    reach = critical / 2.0
    near = [e for low, _, _, high in sides for e in (low, high) if e is not None and e <= reach]
    if len(near) < 3:
        return depth
    gaps = [min(s, critical) / critical for _, s, _, _ in sides if s is not None]
    return depth * max([max(near) / reach, *gaps])
