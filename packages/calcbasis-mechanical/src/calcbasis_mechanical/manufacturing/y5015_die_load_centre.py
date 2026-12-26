"""mechanical/Y-5015 — load centre of a progressive die."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CORNER_LOADS, FORCE_SUM, need, scope_error

CALC_ID = "mechanical/Y-5015"


GUIDES = ("guide_length", "guide_width")


def _formula(v, ctx):
    rows = v["stations"]
    total = sum(r["force"] for r in rows)
    if total <= 0.0:
        raise scope_error(CALC_ID, "no station carries a force.", "Give at least one force above zero.")
    x = sum(r["force"] * r["x"] for r in rows) / total
    y = sum(r["force"] * r["y"] for r in rows) / total
    moment = total * math.hypot(x, y) / 1000.0
    out = {"total_force": total, "centre_x": x, "centre_y": y, "moment": moment}
    if any(v[k] is not None for k in GUIDES):
        need(CALC_ID, v, GUIDES, "the load of the corners")
        uneven = abs(x) / (2.0 * v["guide_length"]) + abs(y) / (2.0 * v["guide_width"])
        out |= {"largest_corner": total * (0.25 + uneven), "smallest_corner": total * (0.25 - uneven)}
        if uneven > 0.25 * (1.0 + 1e-9):
            ctx.warn(
                "corner_lifts", "One corner of the slide is pulled instead of pressed: move the die or add a station."
            )
    if v["moment_limit"] is not None:
        out["moment_use"] = 100.0 * moment / v["moment_limit"]
        if moment > v["moment_limit"] * (1.0 + 1e-9):
            ctx.warn(
                "moment_too_high", "The tilting moment passes the limit of the press: shift the die by the load centre."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Load centre of a progressive die",
        version="1.0.0",
        summary="Total force of the stations of a progressive or transfer die, the point where it acts, the tilting moment on the slide, the uneven load on the four corners and the shift that would centre the die.",
        keywords=(
            "progressive die",
            "load centre",
            "off-centre load",
            "tilting moment",
            "transfer die",
            "级进模",
            "压力中心",
            "偏心载荷",
            "倾覆力矩",
        ),
        inputs=(
            Param(
                "stations",
                "Forces of the stations at the same moment of the stroke.",
                kind="table",
                fields=(
                    Param("force", "Force of the station.", unit="kN", symbol="F_i", hard_min=0.0),
                    Param("x", "Position along the strip, from the centre of the press.", unit="mm", symbol="x_i"),
                    Param(
                        "y",
                        "Position across the strip, from the centre of the press.",
                        unit="mm",
                        symbol="y_i",
                        required=False,
                        default=0.0,
                        default_reason="on the centre line",
                    ),
                ),
                min_rows=1,
                max_rows=100,
            ),
            Param(
                "guide_length",
                "Distance of the slide guides or connecting points along the strip.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "guide_width",
                "Distance of the guides or points across the strip.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment_limit",
                "Tilting moment that the press maker allows.",
                unit="kN*m",
                symbol="M_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_force", "Sum of the forces.", "kN", "F"),
            Output("centre_x", "Load centre along the strip.", "mm", "x_c"),
            Output("centre_y", "Load centre across the strip.", "mm", "y_c"),
            Output("moment", "Tilting moment on the slide.", "kN*m", "M"),
            Output("largest_corner", "Largest load of the four corners.", "kN", "F_1"),
            Output("smallest_corner", "Smallest load of the four corners; below zero it pulls.", "kN", "F_2"),
            Output("moment_use", "Tilting moment over the limit.", "percent", "u_M"),
        ),
        formulas=(
            "F = ΣF_i, x_c = Σ(F_i·x_i)/F, y_c = Σ(F_i·y_i)/F",
            "M = F·√(x_c² + y_c²)",
            "F_1, F_2 = F·(1/4 ± |x_c|/(2·a) ± |y_c|/(2·b))",
        ),
        assumptions=(
            "All forces act at the same moment of the stroke.",
            "The slide is rigid and carried by four equal points at the corners.",
        ),
        limitations=(
            "Stations that work at different heights load the press one after the other: check each moment of the stroke on its own.",
            "Springs and strippers count as stations too.",
        ),
        sources=(
            FORCE_SUM,
            CORNER_LOADS,
        ),
        related=(
            "mechanical/Y-5002",
            "mechanical/Y-5007",
            "mechanical/Y-6010",
        ),
        formula=_formula,
    )
)
