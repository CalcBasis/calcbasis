"""mechanical/C-1406 — Shear of a slab without stirrups (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._concrete import CONCRETE, SCOPE_CONCRETE, gb50010
from ._gb import positive, shear_depth_factor

CALC_ID = "mechanical/C-1406"


def _formula(v, ctx):
    ft = CONCRETE[v["concrete"]][1]
    b, h0, shear = v["width"], v["effective_depth"], v["shear"] * 1e3
    factor = shear_depth_factor(h0)
    capacity = 0.7 * factor * ft * b * h0
    ratio = 100.0 * shear / capacity
    needed = shear / (0.7 * ft * b)
    if needed > 800.0:
        needed = (needed / 800.0**0.25) ** (4.0 / 3.0)
        if needed > 2000.0:
            needed = shear / (0.7 * ft * b * 0.4**0.25)
    if ratio > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high",
            f"The slab carries {capacity / 1e3:.4g} kN. It needs an effective depth of {needed:.4g} mm or stirrups.",
        )
    if h0 > 2000.0:
        ctx.warn(
            "very_thick",
            "Above 2000 mm the depth factor no longer falls. 9.1.9 asks for a steel mesh inside very thick slabs.",
        )
    return {"capacity": capacity / 1e3, "utilization": ratio, "depth_factor": factor, "needed_depth": needed}


register(
    Calculation(
        id=CALC_ID,
        name="Shear of a slab without stirrups (GB/T 50010)",
        version="1.0.0",
        summary="Shear that a slab or a footing carries in one direction without stirrups, with the factor for thick slabs, and the effective depth that the shear needs.",
        keywords=(
            "one-way shear",
            "slab shear capacity",
            "shear without stirrups",
            "depth factor",
            "βh",
            "板受剪承载力",
            "无腹筋",
            "斜截面受剪",
            "截面高度影响系数",
            "GB 50010",
        ),
        inputs=(
            positive("shear", "Design shear force on the width, with the load factors.", "kN", "V"),
            positive("width", "Width that carries the shear. Take 1000 mm for a strip.", "mm", "b"),
            positive("effective_depth", "Distance from the compression edge to the tension steel.", "mm", "h_0"),
            Param("concrete", "Strength grade of the concrete.", kind="choice", choices=tuple(CONCRETE)),
        ),
        outputs=(
            Output("capacity", "Shear that the slab carries.", "kN", "V_u"),
            Output("utilization", "Shear over the capacity.", "percent", "η"),
            Output("depth_factor", "Factor for the depth of the section.", "1", "β_h"),
            Output("needed_depth", "Smallest effective depth for the shear.", "mm", "h_v"),
        ),
        formulas=(
            "β_h = (800/h_0)^(1/4), with h_0 between 800 and 2000 mm",
            "V_u = 0.7·β_h·f_t·b·h_0",
            "η = V/V_u",
            "h_v: smallest h_0 for which V_u = V",
        ),
        assumptions=("The load is spread over the slab, and the tension steel is anchored past the section.",),
        limitations=(
            SCOPE_CONCRETE,
            "For slabs only. Beams need stirrups.",
            "Punching around a column is another check, and GB 50007 sets the section to check in a footing.",
        ),
        sources=(gb50010("6.3.3, equations 6.3.3-1 and 6.3.3-2", "Shear of slabs without stirrups."),),
        related=(
            "mechanical/C-1401",
            "mechanical/C-4102",
            "mechanical/C-4101",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)
