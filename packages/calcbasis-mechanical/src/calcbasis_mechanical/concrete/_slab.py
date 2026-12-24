"""Punching of slabs to GB/T 50010, 6.5 and Appendix F: perimeter, factors and the moment section."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

from ..foundations._gb import positive

PLACE = Param(
    "place",
    "Place of the column. At an edge or a corner its faces are taken flush with the edge of the slab.",
    kind="choice",
    choices=("inner", "edge", "corner"),
    default="inner",
    default_reason="a column with slab on all sides",
)
COLUMN = (
    positive("column_width", "Side of the column, for an edge column the side along the edge.", "mm", "b_c"),
    positive(
        "column_depth",
        "Other side of the column, for an edge column at right angles to the edge.",
        "mm",
        "h_c",
    ),
)
HEAD = (
    Param(
        "shape",
        "Shape of the column. For circle, column_width is the diameter.",
        kind="choice",
        choices=("rectangle", "circle"),
        default="rectangle",
        default_reason="the usual column",
    ),
    positive("column_width", "Side of the column, for an edge column the side along the edge.", "mm", "b_c"),
    positive(
        "column_depth",
        "Other side of the column, for an edge column at right angles to the edge. Leave out for a circle.",
        "mm",
        "h_c",
        False,
    ),
    PLACE,
)
OPENING = (
    positive("opening_width", "Width of an opening in the slab, across the line to the column.", "mm", "l_2", False),
    positive("opening_length", "Length of the opening along the line to the column.", "mm", "l_1", False),
    positive(
        "opening_distance",
        "Clear distance from the face of the column to the opening.",
        "mm",
        "d_o",
        False,
    ),
)


def check_place(v: dict, calc_id: str) -> tuple[float, float, bool]:
    """Sides of the column in mm and whether it is round."""
    if v["effective_depth"] >= v["thickness"]:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: effective_depth must be below thickness.",
            hint="Use the mean of the two layers of bars.",
        )
    if v.get("shape") == "circle":
        if v["place"] != "inner" or v["column_depth"] is not None:
            raise CalcError(
                "out_of_scope",
                f"{calc_id}: a round column is only covered inside the slab, with its diameter as column_width.",
                hint="At an edge use a square of the same area.",
            )
        return v["column_width"], v["column_width"], True
    if v["column_depth"] is None:
        raise CalcError(
            "missing_input",
            f"{calc_id}: a rectangular column needs column_depth.",
            hint="Give the same value twice for a square column.",
        )
    return v["column_width"], v["column_depth"], False


def perimeter(place: str, b: float, h: float, distance: float, round_: bool = False) -> float:
    """Critical perimeter at a distance from the faces of the column. b runs along a free edge."""
    if round_:
        return math.pi * (b + 2.0 * distance)
    if place == "inner":
        return 2.0 * (b + h) + 8.0 * distance
    if place == "edge":
        return b + 2.0 * h + 4.0 * distance
    return b + h + 2.0 * distance


def cut_by_opening(v: dict, b: float, h: float, h0: float, calc_id: str) -> float:
    """Length of the perimeter between the tangents to an opening (6.5.2), for the worse face of the column."""
    names = ("opening_width", "opening_length", "opening_distance")
    given = [v[name] is not None for name in names]
    if not any(given):
        return 0.0
    if not all(given):
        raise CalcError(
            "missing_input",
            f"{calc_id}: an opening needs {', '.join(names)}.",
            hint="Give all three or none.",
        )
    across, along, clear = (v[name] for name in names)
    if clear > 6.0 * h0:
        return 0.0
    if along > across:
        across = math.sqrt(along * across)
    cut = max(across * (side + h0) / (side + 2.0 * clear) for side in (b, h))
    if cut > min(b, h) + h0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the opening takes away {cut:.4g} mm, more than one side of the perimeter.",
            hint="Move the opening away from the column or make it smaller.",
        )
    return cut


def punching_factors(place: str, b: float, h: float, round_: bool, h0: float, around: float) -> tuple[float, float]:
    """η1 and η2 of 6.5.1."""
    ratio = 2.0 if round_ else min(max(max(b, h) / min(b, h), 2.0), 4.0)
    side = {"inner": 40.0, "edge": 30.0, "corner": 20.0}[place]
    return 0.4 + 1.2 / ratio, 0.5 + side * h0 / (4.0 * around)


def section_moment(along: float, across: float, h0: float, free_end: bool, free_side: bool) -> dict[str, float]:
    """Moment section of Appendix F for one direction. free_end: the slab ends behind the column in this direction.

    free_side: it ends beside the column. near is the face inside the slab (AB), far the opposite one (CD).
    """
    a_t = along + (h0 / 2.0 if free_end else h0)
    a_m = across + (h0 / 2.0 if free_side else h0)
    sides = 1.0 if free_side else 2.0
    near = sides * a_t**2 / 2.0 / (a_m + sides * a_t) if free_end else a_t / 2.0
    far = a_t - near
    inertia = h0 * (
        sides * a_t**3 / 12.0
        + a_m * near**2
        + (0.0 if free_end else a_m * far**2)
        + sides * a_t * (a_t / 2.0 - near) ** 2
    )
    return {
        "inertia": inertia,
        "near": near,
        "far": far,
        "offset": far - along / 2.0 if free_end else 0.0,
        "share": 1.0 - 1.0 / (1.0 + 2.0 / 3.0 * math.sqrt(a_t / a_m)),
    }
