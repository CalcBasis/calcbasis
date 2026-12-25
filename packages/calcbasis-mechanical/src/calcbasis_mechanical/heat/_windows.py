"""Windows and curtain walls to GB 50176-2016: inputs and rows shared by the calculations H-7201 to H-7204."""

from __future__ import annotations

from calcbasis import Param

from ._common import positive


def part_table(name: str, description: str, *more: Param, min_rows: int = 0) -> Param:
    """Glass panes, frames or panels of a window, each with its area."""
    return Param(
        name,
        description,
        kind="table",
        fields=(positive("area", "Area seen from the room.", "m**2", "A_i"), *more),
        min_rows=min_rows,
        max_rows=12,
        **({} if min_rows else {"required": False}),
    )


def direct_share(side: float, along: float, reach_side: float, reach_along: float) -> float:
    """Share of a window still in the sun under a plate on one of its sides.

    The plate runs along the side `along`; its shadow falls `reach_side` away from it and `reach_along` along it.
    The shadow is a leaning band, which leaves a corner lit: the three shapes of tables C.8.1 and C.8.2-1.
    """
    if reach_side <= 0.0:
        return 1.0
    if reach_side <= side and reach_along <= along:
        lit = (side - reach_side) * along + 0.5 * reach_side * reach_along
    elif reach_along * side <= reach_side * along:
        lit = 0.5 * side * side * reach_along / reach_side
    else:
        lit = side * along - 0.5 * along * along * reach_side / reach_along
    return lit / (side * along)
