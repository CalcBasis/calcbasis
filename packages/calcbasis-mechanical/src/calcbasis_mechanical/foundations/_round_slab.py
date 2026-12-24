"""Slab of a round or ring-shaped footing below a circular wall (GB 50051-2013, 12.4; GB 50135-2019, 7.3)."""

from __future__ import annotations

import math

from calcbasis import CalcError

from ._gb import not_negative, positive

OUTER = positive("outer_radius", "Outer radius of the slab.", "m", "r_1")
WALL_OUT = positive("wall_outer_radius", "Outer radius of the wall where it meets the slab.", "m", "r_2")
WALL_IN = positive("wall_inner_radius", "Inner radius of the wall where it meets the slab.", "m", "r_3")
HOLE = positive("inner_radius", "Radius of the hole in the slab.", "m", "r_4")
LOADS = (
    positive(
        "load", "Design load on the slab, without the weight of the footing and of the soil on it.", "kN", "N", False
    ),
    not_negative("moment", "Design moment at the underside of the slab.", "kN*m", "M", False),
    positive(
        "net_pressure",
        "Net design pressure halfway along the outer overhang. Give it in place of the load, for example when one edge lifts off.",
        "kPa",
        "p_n",
        False,
    ),
)
EVEN = "The slab is calculated for an even pressure, taken halfway along the outer overhang on the pressed side."
WEDGES = "The moments come from the state in which the slab has cracked into wedges, not from elastic theory."


def radii(v: dict, hole: float, calc_id: str) -> tuple[float, float, float, float]:
    """Outer radius, both radii of the wall and the radius midway in the wall, in m."""
    r1, r2, r3 = v["outer_radius"], v["wall_outer_radius"], v["wall_inner_radius"]
    if not hole < r3 < r2 < r1:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the radii must fall from the outer edge of the slab over the wall to the inside.",
            hint="outer_radius > wall_outer_radius > wall_inner_radius, and a hole must be smaller than all of them.",
        )
    return r1, r2, r3, (r2 + r3) / 2.0


def net_pressure(v: dict, hole: float, calc_id: str) -> tuple[float, float | None]:
    """Pressure at the middle of the outer overhang, and the smallest pressure at the edge if it follows from the load."""
    if (v["load"] is None) == (v["net_pressure"] is None) or (v["load"] is None and v["moment"] is not None):
        raise CalcError(
            "missing_input" if v["load"] is None and v["net_pressure"] is None else "invalid_value",
            f"{calc_id}: give either load, with moment if there is one, or net_pressure.",
            hint="net_pressure already contains the effect of the moment.",
        )
    if v["load"] is None:
        return v["net_pressure"], None
    r1, r2, moment = v["outer_radius"], v["wall_outer_radius"], v["moment"] or 0.0
    area, inertia = math.pi * (r1**2 - hole**2), math.pi / 4.0 * (r1**4 - hole**4)
    mean = v["load"] / area
    return mean + moment / inertia * (r1 + r2) / 2.0, mean - moment / inertia * r1


def cantilever(r1: float, r: float) -> float:
    """Moment about the circle r of an even pressure of 1 on the ring outside it, per radian."""
    return (2.0 * r1**3 - 3.0 * r1**2 * r + r**3) / 6.0


def inward(r4: float, r: float) -> float:
    """The same for the ring between r4 and r, inside the circle."""
    return (2.0 * r4**3 - 3.0 * r4**2 * r + r**3) / 6.0


def lifting(v: dict, least: float | None, ctx) -> dict[str, float]:
    """Load from above on an outer overhang whose edge lifts (12.4.9)."""
    if least is None:
        return {}
    pull = max(-least, 0.0)
    if pull > 0.0:
        ctx.warn(
            "steel_on_top_outside",
            "The pressed side turns, so the other edge gets less than the weight of footing and soil: the outer overhang needs steel at its top.",
        )
    return {"top_pressure": pull, "top_moment": pull * (v["outer_radius"] - v["wall_outer_radius"]) ** 2 / 2.0}


def steel(v: dict, moment: float) -> float:
    """Bars in mm2 per metre, with a lever arm of 0.9 of the effective depth."""
    return max(moment, 0.0) * 1e6 / (0.9 * v["steel_strength"] * v["effective_depth"])


def bars_wanted(v: dict, calc_id: str) -> bool:
    if (v["effective_depth"] is None) != (v["steel_strength"] is None):
        raise CalcError(
            "missing_input",
            f"{calc_id}: give effective_depth and steel_strength together.",
            hint="Leave both out to get only the moments.",
        )
    return v["effective_depth"] is not None
