"""Rules of JGJ 149 that the calculations of L-, T- and cross-shaped columns share."""

from __future__ import annotations

import itertools

from calcbasis import CalcError, Param

from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive

SCOPE_SHAPED = "Follows JGJ 149-2017 and GB/T 50010 with its partial revision of 2024."
GAMMA_SHAPED = 0.85  # γ_RE in shear, 5.2.1 and 5.3.2
jgj149 = _read(
    "JGJ 149-2017, Technical specification for concrete structures with specially shaped columns",
    _MOHURD,
    2017,
    _LIBRARY + "ddecfc5aec.html",
)
SHAPE_NAMES = {"l": "L-shaped", "t": "T-shaped", "cross": "cross-shaped", "z": "Z-shaped"}
QUAKE = Param(
    "seismic",
    "yes: the forces come from a combination with an earthquake.",
    kind="choice",
    choices=("no", "yes"),
    default="yes",
    default_reason="these columns are mostly used in regions with earthquakes",
)
TIES = (
    Param(
        "tie_legs",
        "Legs of the ties in this limb, in the direction of the shear force.",
        whole=True,
        unit="1",
        symbol="n",
        hard_min=1.0,
    ),
    positive("tie_diameter", "Diameter of the ties.", "mm", "d_v"),
    positive("tie_spacing", "Spacing of the ties along the column.", "mm", "s"),
)


def between(points: tuple[tuple[float, float], ...], x: float) -> float:
    """Straight lines between the points of a table, flat beyond both ends."""
    if x <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in itertools.pairwise(points):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def limbs(calc_id: str, ctx, pairs: tuple[tuple[float, float], ...]) -> None:
    """Length and thickness of each limb against 2.1.1 and 6.1.4."""
    for length, thick in pairs:
        if length <= thick:
            raise CalcError(
                "invalid_value",
                f"{calc_id}: a limb must be longer than it is thick.",
                hint="The length of a limb is the whole side of the section, with the crossing limb in it.",
            )
        if length > 4.0 * thick * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{calc_id}: a limb is {length / thick:.3g} times as long as thick. JGJ 149 ends at 4.",
                hint="Longer limbs are short-leg walls (mechanical/R-5106).",
            )
    if min(thick for _, thick in pairs) < 200.0:
        ctx.warn("thin_limb", "The limbs should be 200 mm thick at least (6.1.4).")
