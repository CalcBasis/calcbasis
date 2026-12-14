"""Shared pieces for the weld calculations: weld groups treated as lines."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from calcbasis import CalcError, Param, Source
from calcbasis.model import Context

WELD_AS_LINE = Source(
    title="Treating a weld group as a line (unit-throat section properties), as in O. W. Blodgett, "
    "Design of Welded Structures, and Shigley's Mechanical Engineering Design, chapter on welded joints",
    license_status="method_cited",
    note="Textbook method, restated in our own words. Section properties are computed here by direct "
    "integration over straight segments, not taken from tables.",
)
EN_1993_1_8 = Source(
    title="EN 1993-1-8, Eurocode 3: Design of steel structures — Part 1-8: Design of joints (welded connections)",
    publisher="CEN",
    license_status="method_cited",
    note="Definitions of effective throat thickness and effective length of fillet welds, and minimum sizes. "
    "Method cited; text and tables not reproduced.",
)
OWN_GEOMETRY = Source(
    title="Plane geometry and statics (own derivation)",
    license_status="own_derivation",
    note="Derived from first principles; see the formulas listed with the calculation.",
)

_COORD = dict(unit="mm", hard_min=-1.0e5, hard_max=1.0e5, range_reason="Coordinates are limited to ±100 m.")

SEGMENTS = Param(
    "segments",
    "Straight weld runs in the plane of the joint (the x–y plane), each given by its two end points. "
    "Any origin may be used. Approximate curved welds by short straight runs.",
    kind="table",
    fields=(
        Param("x1", "x of the start point.", **_COORD),
        Param("y1", "y of the start point.", **_COORD),
        Param("x2", "x of the end point.", **_COORD),
        Param("y2", "y of the end point.", **_COORD),
    ),
    min_rows=1,
    max_rows=100,
)


@dataclass(frozen=True)
class LineGroup:
    """Properties of a weld group treated as lines of unit throat, about its centroid."""

    length: float  # mm
    cx: float  # mm
    cy: float  # mm
    ix: float  # mm^3, about the centroidal x axis (∫ y² dL)
    iy: float  # mm^3, about the centroidal y axis (∫ x² dL)
    ixy: float  # mm^3 (∫ x·y dL)
    points: tuple[tuple[float, float], ...]  # segment end points, absolute coordinates

    @property
    def j(self) -> float:
        return self.ix + self.iy

    @property
    def collinear(self) -> bool:
        """True when all welds lie on one straight line (no bending stiffness about that line)."""
        return self.ix * self.iy - self.ixy**2 <= 1e-9 * self.j**2


def line_group(segments: Sequence[dict[str, float]], calc_id: str, ctx: Context) -> LineGroup:
    lengths = []
    for index, seg in enumerate(segments):
        length = math.hypot(seg["x2"] - seg["x1"], seg["y2"] - seg["y1"])
        if length <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{calc_id} does not apply to these inputs: segments[{index}] has zero length "
                "(start and end point are the same). No result is returned.",
                hint="Remove the segment or correct its end points.",
                details={"violations": [f"segments[{index}] has zero length"]},
            )
        lengths.append(length)

    seen: set[tuple[float, float, float, float]] = set()
    for index, seg in enumerate(segments):
        ends = sorted([(seg["x1"], seg["y1"]), (seg["x2"], seg["y2"])])
        key = (*ends[0], *ends[1])
        if key in seen:
            ctx.warn(
                "duplicate_segment",
                f"segments[{index}] repeats an earlier segment. It is counted twice. That is correct for a weld on "
                "each side of a thin plate idealised on one line, and a mistake otherwise.",
            )
        seen.add(key)

    total = sum(lengths)
    cx = sum(lg * (s["x1"] + s["x2"]) / 2.0 for lg, s in zip(lengths, segments, strict=True)) / total
    cy = sum(lg * (s["y1"] + s["y2"]) / 2.0 for lg, s in zip(lengths, segments, strict=True)) / total
    ix = iy = ixy = 0.0
    for lg, s in zip(lengths, segments, strict=True):
        dx, dy = s["x2"] - s["x1"], s["y2"] - s["y1"]
        mx, my = (s["x1"] + s["x2"]) / 2.0 - cx, (s["y1"] + s["y2"]) / 2.0 - cy
        # A line of length L about its own midpoint: L³/12 · (sin²θ, cos²θ, sinθ·cosθ) = L/12 · (dy², dx², dx·dy)
        ix += lg * (dy * dy / 12.0 + my * my)
        iy += lg * (dx * dx / 12.0 + mx * mx)
        ixy += lg * (dx * dy / 12.0 + mx * my)
    points = tuple(p for s in segments for p in ((s["x1"], s["y1"]), (s["x2"], s["y2"])))
    return LineGroup(total, cx, cy, ix, iy, ixy, points)
