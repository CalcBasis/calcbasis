"""mechanical/R-3004 — Effective width of a slab under a concentrated load (IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    SCOPE_IS,
    is456,
)
from ._beam import (
    statics,
)
from ._prestress import (
    interpolate,
)

CALC_ID = "mechanical/R-3004"
# Table 14: k for width over span from 0.1 to 1.0
SIMPLE = (0.4, 0.8, 1.16, 1.48, 1.72, 1.96, 2.12, 2.24, 2.36, 2.48)
CONTINUOUS = (0.4, 0.8, 1.16, 1.44, 1.68, 1.84, 1.96, 2.08, 2.16, 2.24)


def _formula(v, ctx):
    width, span, place, contact, load = v["slab_width"], v["span"], v["load_place"], v["contact_width"], v["load"]
    if contact > width * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the load is wider than the slab.", hint="Both are measured along the support."
        )
    edge = v["edge_distance"]
    if edge is not None and edge > width / 2.0 * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: edge_distance is above half of the slab width.",
            hint="Measure from the nearer edge.",
        )
    result = {}
    if v["slab"] == "cantilever":
        if place > span * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the load lies outside the slab.",
                hint="load_place is at most the length of the cantilever.",
            )
        full = 1.2 * place + contact
        cap = width / 3.0
        moment = load * place
    else:
        if place > span / 2.0 * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: load_place is above half of the span.",
                hint="Measure from the nearer support.",
            )
        table = SIMPLE if v["slab"] == "simple" else CONTINUOUS
        ratio = width / span
        k = interpolate([(0.0, 0.0), *((i / 10.0, value) for i, value in enumerate(table, 1))], ratio)
        full = k * place * (1.0 - place / span) + contact
        cap = width
        moment = load * place * (1.0 - place / span) if v["slab"] == "simple" else None
        result.update({"factor": k, "width_ratio": ratio})
    used = min(full, cap)
    if edge is not None and full / 2.0 + edge < used:
        used = full / 2.0 + edge
        ctx.warn("near_edge", "The load is near the free edge of the slab, so the effective width is smaller.")
    if v["slab"] == "cantilever" and used < contact:
        ctx.warn("short_support", "The slab is so narrow that a third of its width is less than the width of the load.")
    result.update({"effective_width": used, "full_width": full})
    if moment is not None:
        result.update({"moment": moment, "moment_per_width": moment / used})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of a slab under a concentrated load (IS 456)",
        version="1.0.0",
        summary="Width of a one-way slab or a cantilever slab that carries a concentrated load, and the moment for one metre of slab, to IS 456, 24.3.2.1.",
        keywords=(
            "concentrated load",
            "effective width",
            "one-way slab",
            "cantilever slab",
            "wheel load",
            "IS 456",
            "Indian standard",
            "印度规范",
            "集中荷载",
            "有效分布宽度",
            "单向板",
            "悬臂板",
        ),
        inputs=(
            Param(
                "slab",
                "simple: simply supported on two opposite edges. continuous: runs on over two opposite supports. cantilever: held at one edge.",
                kind="choice",
                choices=("simple", "continuous", "cantilever"),
            ),
            positive("load", "Concentrated load. Enter the design load if you want the design moment.", "kN", "P"),
            positive("slab_width", "Width of the slab along the support.", "m", "l_w"),
            positive("span", "Effective span, or length of the cantilever.", "m", "l_ef"),
            positive(
                "load_place",
                "Distance of the load from the nearer support, or from the face of the support of a cantilever.",
                "m",
                "x",
            ),
            positive("contact_width", "Width of the loaded area along the support.", "m", "a"),
            not_negative(
                "edge_distance",
                "Distance of the load from the free edge of the slab, for a load near that edge.",
                "m",
                "d_e",
                False,
            ),
        ),
        outputs=(
            Output("effective_width", "Width of the slab that carries the load.", "m", "b_ef"),
            Output(
                "moment_per_width",
                "Largest moment from this load for one metre of width. Not for continuous slabs.",
                "kN*m/m",
                "m",
            ),
            Output("moment", "Largest moment from this load over the whole width.", "kN*m", "M"),
            Output("full_width", "Width before the limits.", "m", "b_0"),
            Output("factor", "Factor of Table 14.", "1", "k"),
            Output("width_ratio", "Width of the slab over its span.", "1", "r"),
        ),
        formulas=(
            "Two supports: b_0 = k·x·(1 − x/l_ef) + a, k from Table 14 for r = l_w/l_ef",
            "Cantilever: b_0 = 1.2·x + a",
            "b_ef = min(b_0, l_w); cantilever: b_ef = min(b_0, l_w/3)",
            "Load near a free edge: b_ef ≤ b_0/2 + d_e",
            "Simple slab: M = P·x·(1 − x/l_ef); cantilever: M = P·x",
            "m = M/b_ef",
        ),
        assumptions=(
            "Between the values of Table 14 the factor follows straight lines. Below a ratio of 0.1 it runs to zero.",
        ),
        limitations=(
            SCOPE_IS,
            "Solid slabs only. The code asks for a smaller width if the slab is weaker across the span (24.3.2.2).",
            "If the widths of two loads next to each other overlap, design the common part for both. For loads one behind the other add the moments for one metre.",
            "For a continuous slab find the moment with a beam calculation and divide it by the effective width.",
            "Check shear and punching of the load apart.",
        ),
        sources=(
            is456("24.3.2.1 and Table 14", "Effective width."),
            statics,
        ),
        related=(
            "mechanical/R-3003",
            "mechanical/R-3308",
            "mechanical/R-3204",
        ),
        formula=_formula,
    )
)
