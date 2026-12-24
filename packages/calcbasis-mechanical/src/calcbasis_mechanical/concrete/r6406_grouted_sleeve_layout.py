"""mechanical/R-6406 — Layout of grouted sleeves in precast columns and walls (JGJ 355)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive, zero
from ._beam import (
    CONCRETE_GRADE,
    cube,
)
from .r8301_lifting_loads import jgj1

CALC_ID = "mechanical/R-6406"
jgj355 = _read(
    "JGJ 355-2015 (revised 2023), Technical specification for grout sleeve splicing of rebars",
    _MOHURD,
    2015,
    _LIBRARY + "f18bc9cf1d.html",
)
SIZES = (12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 25.0, 28.0, 32.0, 36.0, 40.0)
COVERS = {"column": 20.0, "wall": 15.0}


def _formula(v, ctx):
    bar, size, outer = v["bar_diameter"], v["sleeve_size"], v["sleeve_diameter"]
    if bar not in SIZES or size not in SIZES:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: this is no size of a ribbed bar.",
            hint="Sizes: 12, 14, 16, 18, 20, 22, 25, 28, 32, 36 and 40 mm.",
        )
    if outer <= size:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the sleeve is not wider than its bar.",
            hint="sleeve_diameter is the outer diameter.",
        )
    steps = SIZES.index(size) - SIZES.index(bar)
    if steps < 0:
        ctx.warn("bar_too_thick", "The bar is thicker than the sleeve allows.")
    elif steps >= 2:
        ctx.warn("bar_too_thin", "The bar is two or more sizes below the sleeve. The code does not allow this.")
    elif steps == 1:
        ctx.warn("bar_one_size_less", "The bar should have the size of the sleeve. One size less is only just allowed.")
    if cube(v["concrete"]) < 30.0:
        ctx.warn("weak_concrete", "Members with grouted sleeves should have concrete of at least C30.")
    least = COVERS[v["member"]]
    cover = v["cover"] if v["cover"] is not None else least
    if cover < least * (1.0 - 1e-9):
        ctx.warn("thin_cover", f"The cover of the ties at the sleeves must be at least {least:.0f} mm.")
    edge = cover + v["tie_diameter"] + outer / 2.0
    between = v["width"] - 2.0 * edge
    count = int(v["bars"])
    spacing = between / (count - 1)
    clear = spacing - outer
    if clear <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the sleeves do not fit side by side.",
            hint="Use fewer, thicker bars or a wider member.",
        )
    if clear < 25.0 * (1.0 - 1e-9):
        ctx.warn("sleeves_too_close", "The clear distance of the sleeves must be at least 25 mm.")
    return {
        "clear_distance": clear,
        "bar_spacing": spacing,
        "bar_edge": edge,
        "effective_depth": v["height"] - edge if v["height"] is not None else v["width"] - edge,
        "most_bars": float(math.floor(between / (outer + 25.0) + 1e-9) + 1),
        "least_width": (count - 1) * (outer + 25.0) + 2.0 * edge,
        "projecting_length": v["insertion"] + v["joint"] + v["allowance"],
        "size_steps": float(steps),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Layout of grouted sleeves in precast columns and walls (JGJ 355)",
        version="1.0.0",
        summary="Clear distance of grouted sleeves, place of the bars in the section, length of the bars that stick out of the lower member, and the rules for bar size and concrete, to JGJ 355, chapter 4, and JGJ 1, 6.5.3.",
        keywords=(
            "grouted sleeve",
            "sleeve connection",
            "precast column",
            "precast wall",
            "splice sleeve",
            "clear distance",
            "projecting bar",
            "套筒灌浆连接",
            "灌浆套筒",
            "预制柱",
            "预制剪力墙",
            "套筒净距",
            "外露长度",
            "JGJ 355",
        ),
        inputs=(
            Param("member", "column or wall.", kind="choice", choices=("column", "wall")),
            positive("bar_diameter", "Diameter of the bar at the grouted end.", "mm", "d"),
            positive("sleeve_size", "Bar size that the sleeve is made for.", "mm", "d_s"),
            positive("sleeve_diameter", "Outer diameter of the sleeve.", "mm", "D"),
            positive("width", "Length of the face along which the sleeves stand.", "mm", "b"),
            positive(
                "height", "Other side of the section, for the effective depth. Left out: a square.", "mm", "h", False
            ),
            Param(
                "bars",
                "Number of sleeves in the row along this face.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=2.0,
                hard_max=200.0,
            ),
            positive(
                "tie_diameter",
                "Diameter of the ties, or of the horizontal bars of a wall, outside the sleeves.",
                "mm",
                "d_v",
            ),
            positive("cover", "Cover of these ties at the sleeves. Left out: the least of the code.", "mm", "c", False),
            CONCRETE_GRADE,
            positive("insertion", "Length of the bar inside the sleeve, from the maker of the sleeve.", "mm", "l_s"),
            Param(
                "joint",
                "Height of the joint under the member.",
                unit="mm",
                symbol="t_j",
                default=20.0,
                default_reason="usual joint",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            zero(
                "allowance", "Extra length for tolerances. The bar must still fit into the sleeve.", "mm", "Δ_l", "none"
            ),
        ),
        outputs=(
            Output("clear_distance", "Clear distance of two sleeves. At least 25 mm.", "mm", "s_n"),
            Output("bar_spacing", "Distance of the bars.", "mm", "s"),
            Output("bar_edge", "From the centre of a bar to the face of the member.", "mm", "a_s"),
            Output("effective_depth", "Effective depth of the section at the sleeves.", "mm", "h_0"),
            Output("most_bars", "Most sleeves that fit in the row.", "1", "n_max"),
            Output("least_width", "Least width for this number of sleeves.", "mm", "b_min"),
            Output("projecting_length", "Length of the bars above the lower member.", "mm", "l_p"),
            Output("size_steps", "Sizes by which the bar is below the sleeve.", "1", "n_d"),
        ),
        formulas=(
            "a_s = c + d_v + D/2, h_0 = h − a_s",
            "s = (b − 2·a_s)/(n − 1), s_n = s − D ≥ 25 mm",
            "n_max = floor[(b − 2·a_s)/(D + 25 mm)] + 1",
            "b_min = (n − 1)·(D + 25 mm) + 2·a_s",
            "l_p = l_s + t_j + Δ_l",
            "c ≥ 20 mm for columns, 15 mm for walls",
        ),
        assumptions=("One row of alike sleeves along the face, with one sleeve in each corner.",),
        limitations=(
            "Follows JGJ 355-2015 with its revision of 2023 and JGJ 1-2014. No newer edition was found in December 2026; check before use.",
            "In walls the sleeves often stand in two rows or staggered. Use the rule for the clear distance there by hand.",
            "The bars must not have a higher grade than the sleeve is made for. The threaded end of a half-grouted sleeve needs a bar of exactly its size.",
            "A member that is wholly in tension in a frequent earthquake should not have all its bars joined at one section.",
        ),
        sources=(
            jgj355("4.0.2 to 4.0.6", "Concrete, size of the bars, clear distance and projecting length."),
            jgj1("6.5.3", "Cover and clear distance of the sleeves."),
        ),
        related=(
            "mechanical/R-6403",
            "mechanical/R-8304",
        ),
        formula=_formula,
    )
)
