"""Shared pieces for bolt-group calculations: identical bolts treated as points in a plane."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from calcbasis import CalcError, Param, Source

BOLT_GROUP_ELASTIC = Source(
    title="Elastic analysis of a bolt group with identical bolts on a rigid plate "
    "(for example Shigley's Mechanical Engineering Design, chapter on screws and fasteners: "
    "bolted joints loaded in shear and in tension by eccentric loads)",
    license_status="method_cited",
    note="Textbook method, restated in our own words. Group properties are computed here from the bolt "
    "positions, not taken from tables.",
)
OWN_STATICS = Source(
    title="Plane geometry and statics (own derivation)",
    license_status="own_derivation",
    note="Derived from first principles; see the formulas listed with the calculation.",
)

_COORD = dict(unit="mm", hard_min=-1.0e5, hard_max=1.0e5, range_reason="Coordinates are limited to ±100 m.")

BOLTS = Param(
    "bolts",
    "Position of each bolt in the plane of the joint (the x–y plane), one row per bolt. Any origin may be used. "
    "All bolts are taken to be the same size and material.",
    kind="table",
    fields=(
        Param("x", "x of the bolt axis.", **_COORD),
        Param("y", "y of the bolt axis.", **_COORD),
    ),
    min_rows=2,
    max_rows=200,
)


def reject(calc_id: str, problem: str, hint: str) -> CalcError:
    return CalcError(
        "out_of_scope",
        f"{calc_id} does not apply to these inputs: {problem}. No result is returned.",
        hint=hint,
        details={"violations": [problem]},
    )


@dataclass(frozen=True)
class BoltGroup:
    """Properties of a group of identical bolts (unit area each) about its centroid."""

    count: int
    cx: float  # mm
    cy: float  # mm
    ix: float  # mm^2, Σ (y − ȳ)²
    iy: float  # mm^2, Σ (x − x̄)²
    ixy: float  # mm^2, Σ (x − x̄)(y − ȳ)
    points: tuple[tuple[float, float], ...]  # absolute coordinates, in input order

    @property
    def j(self) -> float:
        return self.ix + self.iy

    @property
    def collinear(self) -> bool:
        """True when all bolts lie on one straight line."""
        return self.ix * self.iy - self.ixy**2 <= 1e-9 * self.j**2

    @property
    def line_direction(self) -> tuple[float, float]:
        """Unit vector along the line of a collinear group."""
        x1, y1 = self.points[0]
        far = max(self.points, key=lambda p: math.hypot(p[0] - x1, p[1] - y1))
        length = math.hypot(far[0] - x1, far[1] - y1)
        return (far[0] - x1) / length, (far[1] - y1) / length


def bolt_group(bolts: Sequence[dict[str, float]], calc_id: str) -> BoltGroup:
    points = tuple((row["x"], row["y"]) for row in bolts)
    seen: dict[tuple[float, float], int] = {}
    for index, point in enumerate(points):
        if point in seen:
            raise reject(
                calc_id,
                f"bolts[{index}] is at the same position as bolts[{seen[point]}]",
                "Give each bolt once, at its own position.",
            )
        seen[point] = index
    n = len(points)
    cx = sum(x for x, _ in points) / n
    cy = sum(y for _, y in points) / n
    ix = sum((y - cy) ** 2 for _, y in points)
    iy = sum((x - cx) ** 2 for x, _ in points)
    ixy = sum((x - cx) * (y - cy) for x, y in points)
    return BoltGroup(n, cx, cy, ix, iy, ixy, points)
