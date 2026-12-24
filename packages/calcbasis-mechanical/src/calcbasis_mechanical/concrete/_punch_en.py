"""Punching of slabs on columns to EN 1992-1-1, 6.4: what the check without and with shear steel share."""

from __future__ import annotations

import math
from typing import NamedTuple

from calcbasis import CalcError, Param

from ..foundations._gb import not_negative, positive, zero
from ._abroad import ALPHA_CC, CYLINDER, SAFETY, check_range, en_softening

ROUGH_FACTOR = {"interior": 1.15, "edge": 1.4, "corner": 1.5}  # Figure 6.21N
PUNCHING = (
    positive("shear", "Design force from the slab into the column.", "kN", "V_Ed"),
    Param(
        "place",
        "Place of the column in the slab.",
        kind="choice",
        choices=("interior", "edge", "corner"),
    ),
    Param(
        "column_shape",
        "Shape of the column.",
        kind="choice",
        choices=("rectangle", "circle"),
        default="rectangle",
        default_reason="the usual shape",
    ),
    positive(
        "column_length",
        "Side of the column at right angles to the slab edge, or the diameter of a round column.",
        "mm",
        "c_1",
    ),
    positive("column_width", "Side of the column along the slab edge. Leave it out for a circle.", "mm", "c_2", False),
    zero(
        "edge_gap",
        "Distance from the outer face of an edge or corner column to the slab edge.",
        "mm",
        "g",
        "the column is flush with the edge",
    ),
    positive("effective_depth", "Mean effective depth of the two directions.", "mm", "d"),
    CYLINDER,
    Param(
        "steel_ratio_y",
        "Top bars over the effective section in one direction, on the column width plus 3·d each side.",
        unit="percent",
        symbol="ρ_ly",
        hard_min=0.0,
        hard_max=4.0,
        range_reason="more steel is not allowed outside laps",
    ),
    Param(
        "steel_ratio_z",
        "The same in the other direction.",
        unit="percent",
        symbol="ρ_lz",
        hard_min=0.0,
        hard_max=4.0,
        range_reason="more steel is not allowed outside laps",
    ),
    Param(
        "load_factor",
        "Factor for the moment from slab to column, from mechanical/C-4302. Left out: 1.15 inside, 1.4 at an edge, 1.5 at a corner.",
        unit="1",
        symbol="β",
        required=False,
        hard_min=1.0,
    ),
    not_negative(
        "lost_length",
        "Part of the control perimeter that openings within 6·d of the column take away.",
        "mm",
        "u_o",
        False,
    ),
    zero("compression", "Mean compression of the slab, for example from prestress.", "MPa", "σ_cp", "no axial force"),
    ALPHA_CC,
    SAFETY,
)


class Punch(NamedTuple):
    """Lengths in mm, stresses in MPa."""

    d: float
    beta: float
    at_column: float
    basic: float
    column_stress: float
    column_limit: float
    stress: float
    strength: float
    depth_factor: float
    ratio: float
    straight: float
    turn: float


def read_punching(v, calc_id: str) -> Punch:
    place, round_column = v["place"], v["column_shape"] == "circle"
    c1, c2, d, gap = v["column_length"], v["column_width"], v["effective_depth"], v["edge_gap"]
    f = v["concrete_strength"]
    check_range("en1992", f, None, calc_id)
    if round_column != (c2 is None):
        raise CalcError(
            "invalid_value" if round_column else "missing_input",
            f"{calc_id}: a rectangle needs column_length and column_width, a circle only column_length as its diameter.",
            hint="Set column_shape to match the column.",
        )
    if round_column and place != "interior":
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the standard gives the perimeter at the face only for rectangular edge and corner columns.",
            hint="Use a square column that fits inside the circle, on the safe side.",
        )
    if gap and place == "interior":
        raise CalcError(
            "invalid_value",
            f"{calc_id}: edge_gap is for edge and corner columns.",
            hint="Leave it out, or change place.",
        )
    if round_column:
        at_column, straight, turn = math.pi * c1, math.pi * c1, 2.0 * math.pi
    else:
        inner = 2.0 * (c1 + c2)
        at_column, straight, turn = inner, inner, 2.0 * math.pi
        if place == "edge":
            at_column = c2 + min(3.0 * d, 2.0 * c1)
            straight, turn = c2 + 2.0 * (c1 + gap), math.pi
        elif place == "corner":
            at_column = min(3.0 * d, c1 + c2)
            straight, turn = c1 + c2 + 2.0 * gap, math.pi / 2.0
        if straight + turn * 2.0 * d > inner + 4.0 * math.pi * d:
            straight, turn = inner, 2.0 * math.pi
    basic = straight + turn * 2.0 * d - (v["lost_length"] or 0.0)
    if basic <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the openings take away the whole control perimeter.",
            hint="Check lost_length.",
        )
    ratio = min(math.sqrt(v["steel_ratio_y"] * v["steel_ratio_z"]), 2.0)
    factor = min(1.0 + math.sqrt(200.0 / d), 2.0)
    least = 0.035 * factor**1.5 * math.sqrt(f)
    strength = max(strength_by_steel(f, ratio, factor, v["concrete_factor"]), least) + 0.1 * v["compression"]
    beta = v["load_factor"] if v["load_factor"] is not None else ROUGH_FACTOR[place]
    force = beta * v["shear"] * 1e3
    return Punch(
        d=d,
        beta=beta,
        at_column=at_column,
        basic=basic,
        column_stress=force / (at_column * d),
        column_limit=0.4 * en_softening(f) * v["long_term_factor"] * f / v["concrete_factor"],
        stress=force / (basic * d),
        strength=strength,
        depth_factor=factor,
        ratio=ratio,
        straight=straight,
        turn=turn,
    )


def strength_by_steel(f: float, ratio: float, factor: float, partial: float) -> float:
    """First part of Expression (6.47), MPa. ratio in percent."""
    return 0.18 / partial * factor * (ratio * f) ** (1.0 / 3.0)
