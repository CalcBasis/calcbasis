"""mechanical/R-3103 — Yield lines: single load and free edge."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-3103"


def _smallest(value, low, high):
    """Smallest value between low and high: a scan, then a golden section around its best point."""
    steps = [low + (high - low) * i / 400.0 for i in range(1, 401)]
    best = min(range(400), key=lambda i: value(steps[i]))
    a, b = steps[max(best - 1, 0)], steps[min(best + 1, 399)]
    ratio = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(80):
        c, d = b - ratio * (b - a), a + ratio * (b - a)
        if value(c) <= value(d):
            b = d
        else:
            a = c
    return (a + b) / 2.0


def _formula(v, ctx):
    sag, hog = v["span_strength"], v["support_strength"]
    if v["case"] == "single_load":
        reach, patch = v["fan_radius"], v["patch_radius"]
        if v["free_length"] is not None or v["depth"] is not None or v["given_even_load"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a single load needs no free_length, depth and given_even_load.",
                hint="Leave them out, or choose case free_edge.",
            )
        spread = 1.0
        if patch > 0.0:
            if reach is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a load on a patch needs fan_radius.",
                    hint="Use the distance from the load to the nearest support or opening.",
                )
            if patch >= reach:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: patch_radius must be below fan_radius.",
                    hint="Both start at the centre of the load.",
                )
            spread = 1.0 - 2.0 * patch / (3.0 * reach)
        force = 2.0 * math.pi * (sag + hog) / spread
        result = {"collapse_force": force}
        if v["given_force"] is not None:
            result["utilization"] = 100.0 * v["given_force"] / force
            if v["given_force"] > force * (1.0 + 1e-9):
                ctx.warn("overloaded", "The load is above the collapse load.")
        return result
    a, b = v["free_length"], v["depth"]
    if a is None or b is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a slab with a free edge needs free_length and depth.",
            hint="free_length runs along the free edge, depth across it.",
        )
    if v["given_force"] is not None or v["fan_radius"] is not None or v["patch_radius"] > 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: free_edge needs no given_force, fan_radius and patch_radius.",
            hint="Leave them out, or choose case single_load.",
        )
    base = v["base_strength"] if v["base_strength"] is not None else hog
    edge = v["edge_load"]

    def middle(c):
        work = 4.0 * (sag + hog) * b / a + (sag + base) * a / c
        return (work - edge * a / 2.0) / ((b - c) * a / 2.0 + a * c / 3.0)

    def corners(e):
        work = 2.0 * (sag + hog) * b / e + (2.0 * sag * e + base * a) / b
        return (work - edge * (a - e)) / ((a - 2.0 * e) * b / 2.0 + 2.0 * e * b / 3.0)

    c, e = _smallest(middle, 0.0, b), _smallest(corners, 0.0, a / 2.0)
    first, second = middle(c), corners(e)
    load = min(first, second)
    if load <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load along the free edge alone is above the strength.",
            hint="Make the slab stronger, or add an edge beam.",
        )
    result = {
        "collapse_load": load,
        "middle_line_load": first,
        "middle_line_start": c,
        "corner_line_load": second,
        "corner_line_end": e,
        "governing": 1.0 if first <= second else 2.0,
    }
    if v["given_even_load"] is not None:
        result["utilization"] = 100.0 * v["given_even_load"] / load
        if v["given_even_load"] > load * (1.0 + 1e-9):
            ctx.warn("overloaded", "The load is above the collapse load.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Yield lines: single load and free edge",
        version="1.0.0",
        summary="Collapse load of a slab by yield lines for a single load inside a slab, and for an evenly loaded slab on three sides with one free edge.",
        keywords=(
            "yield line",
            "plastic slab",
            "point load",
            "free edge",
            "collapse load",
            "fan mechanism",
            "three sides supported",
            "塑性铰线",
            "集中荷载",
            "自由边",
            "三边支承板",
            "极限荷载",
        ),
        inputs=(
            Param(
                "case",
                "single_load: one load inside a slab, far from free edges. free_edge: even load on a rectangle with three supported sides.",
                kind="choice",
                choices=("single_load", "free_edge"),
            ),
            positive(
                "span_strength",
                "Bending strength per metre with tension at the bottom, the same in both directions.",
                "kN*m/m",
                "m",
            ),
            zero(
                "support_strength",
                "Bending strength per metre with tension at the top: around a single load, or at the two supported sides that meet the free edge.",
                "kN*m/m",
                "m_s",
                "no top bars, or simple supports",
            ),
            positive(
                "base_strength",
                "The same at the side opposite the free edge. Left out: as support_strength.",
                "kN*m/m",
                "m_b",
                False,
            ),
            zero("patch_radius", "Radius of the loaded circle of a single load.", "m", "r_p", "a point load"),
            positive(
                "fan_radius", "Distance from the single load to the nearest support or opening.", "m", "r_f", False
            ),
            positive("given_force", "Design value of the single load, for a check.", "kN", "F", False),
            positive("free_length", "Length of the free edge.", "m", "a", False),
            positive("depth", "Length of the two sides that meet the free edge.", "m", "b", False),
            zero(
                "edge_load", "Line load along the free edge, such as a railing or a wall.", "kN/m", "g", "no line load"
            ),
            positive("given_even_load", "Design even load, for a check.", "kPa", "q", False),
        ),
        outputs=(
            Output("collapse_force", "Collapse value of the single load.", "kN", "F_u"),
            Output("collapse_load", "Collapse value of the even load.", "kPa", "q_u"),
            Output("utilization", "Load over collapse load.", "percent", "η"),
            Output(
                "governing",
                "1: a yield line runs from the middle of the free edge. 2: the yield lines run from the corners to the free edge.",
                "1",
                "k",
            ),
            Output("middle_line_load", "Collapse load of pattern 1.", "kPa", "q_1"),
            Output(
                "middle_line_start",
                "Distance from the opposite side to the point where the lines of pattern 1 meet.",
                "m",
                "c",
            ),
            Output("corner_line_load", "Collapse load of pattern 2.", "kPa", "q_2"),
            Output(
                "corner_line_end", "Distance along the free edge from its corner to the line of pattern 2.", "m", "e"
            ),
        ),
        formulas=(
            "Single load: F_u = 2·π·(m + m_s)/(1 − 2·r_p/(3·r_f))",
            "q_1 = [4·(m + m_s)·b/a + (m + m_b)·a/c − g·a/2]/[(b − c)·a/2 + a·c/3], smallest for 0 < c ≤ b",
            "q_2 = [2·(m + m_s)·b/e + (2·m·e + m_b·a)/b − g·(a − e)]/[(a − 2·e)·b/2 + 2·e·b/3], smallest for 0 < e ≤ a/2",
            "q_u = min(q_1, q_2)",
        ),
        assumptions=(
            "The slab is ductile enough to turn along the lines, so it has little steel.",
            "The bars run through in both directions with the same strength.",
            "The work of the loads equals the work along the yield lines.",
        ),
        limitations=(
            "Yield lines give an upper limit. A pattern that was not tried could give a lower load, so keep a reserve. Ten percent is common for such simple patterns.",
            "The corners are held down. If they can lift, the load is a little smaller.",
            "Check punching under a single load on its own, for example with mechanical/R-3301. It often governs.",
            "A single load close to a free edge or a corner has other patterns and a smaller collapse load.",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-3102",
            "mechanical/R-3101",
            "mechanical/R-3104",
            "mechanical/R-3301",
        ),
        formula=_formula,
    )
)
