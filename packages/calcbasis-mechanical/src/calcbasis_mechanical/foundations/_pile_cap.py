"""Pile caps: equal squares of round sections, and the truss of struts and ties (IDs C-70xx, C-71xx)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

SCOPE = "Follows JGJ 94-2008 and GB 50007-2011, with GB 55003-2021 where it replaces them. Regional codes may set other values."
NET_LOADS = "The pile loads are design loads without the weight of the cap and of the soil on it."
_SQUARE = {"jgj94": 0.8, "gb50007": 0.886}
RULES = Param(
    "code",
    "Rule set where the two codes differ: JGJ 94-2008 or GB 50007-2011.",
    kind="choice",
    choices=("jgj94", "gb50007"),
    default="jgj94",
    default_reason="the code for pile foundations",
)
COLUMN_SHAPE = Param(
    "column_shape",
    "Section of the column.",
    kind="choice",
    choices=("rectangle", "round"),
    default="rectangle",
    default_reason="most columns are rectangular",
)


def column_sides(v: dict, calc_id: str) -> tuple[float, float]:
    """Sides of the column in m; a round one becomes a square."""
    if v["column_shape"] == "rectangle":
        return v["column_x"], v["column_x"] if v["column_y"] is None else v["column_y"]
    if v["column_y"] is not None:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: a round column has one diameter.",
            hint="Give the diameter as column_x and leave column_y out.",
        )
    side = _SQUARE[v["code"]] * v["column_x"]
    return side, side


def clamp(value: float, low: float, high: float) -> float:
    return min(max(value, low), high)


def truss(
    count: int, along: float, across: float, load: float, depth: float, column: tuple[float, float]
) -> dict[str, float]:
    """Forces in a cap on 2, 3 or 4 piles. Lengths in one unit. The column load starts at the quarter points of the column."""
    pile = load / count
    if count == 3:
        x, y = along / math.sqrt(3.0), 0.0
    else:
        x = (along - column[0] / 2.0) / 2.0
        y = (across - column[1] / 2.0) / 2.0 if count == 4 else 0.0
    reach = math.hypot(x, y)
    push = pile * reach / depth
    tie = push / math.sqrt(3.0) if count == 3 else pile * x / depth
    return {
        "pile_load": pile,
        "reach": reach,
        "angle": math.degrees(math.atan2(depth, reach)),
        "strut": math.hypot(pile, push),
        "push": push,
        "tie": tie,
        "tie_across": tie if count == 3 else pile * y / depth,
    }


def cap_layout(v: dict, calc_id: str) -> tuple[int, float, float, tuple[float, float]]:
    """Number of piles, spacings and column sides, all in m."""
    count = {"two": 2, "three": 3, "four": 4}[v["pile_count"]]
    along = v["spacing"]
    across = v["spacing_across"]
    if across is not None and count != 4:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: spacing_across belongs to four piles.",
            hint="Leave it out for two or three piles.",
        )
    column = v["column_x"] or 0.0, v["column_y"] if v["column_y"] is not None else v["column_x"] or 0.0
    across = along if across is None else across
    if column[0] >= along or (count == 4 and column[1] >= across):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the column is as wide as the distance between the piles.",
            hint="The load then goes straight into the piles. No truss forms.",
        )
    return count, along, across, column
