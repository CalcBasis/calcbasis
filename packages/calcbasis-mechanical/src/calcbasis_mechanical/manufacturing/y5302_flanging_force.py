"""mechanical/Y-5302 — force to flange a hole."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FLANGE_WORK, scope_error

CALC_ID = "mechanical/Y-5302"


def _formula(v, ctx):
    ratio = v["flange_diameter"] / v["pilot_diameter"]
    if ratio <= 1.0:
        raise scope_error(CALC_ID, "the pilot hole is not smaller than the collar.", "Check both diameters.")
    edge, power = math.log(ratio), v["hardening_exponent"] + 1.0
    # strain x = edge·u² keeps the start smooth for any exponent
    steps = 400

    def part(u):
        x = edge * u * u
        return math.exp(-2.0 * x) * x**power * 2.0 * edge * u

    total = part(0.0) + part(1.0) + sum((4.0 if i % 2 else 2.0) * part(i / steps) for i in range(1, steps))
    outer = 0.5 * v["flange_diameter"]
    density = v["strength_coefficient"] / power * total / (3.0 * steps)
    work = (1.0 + v["friction_share"]) * 2.0 * math.pi * v["thickness"] * outer**2 * density
    stroke = v["stroke"] or 0.5 * (v["flange_diameter"] - v["pilot_diameter"])
    if v["edge_strain_limit"] is not None and edge > v["edge_strain_limit"] * (1.0 + 1e-9):
        ctx.warn("edge_tears", "The edge is stretched past its limit: make the pilot hole larger or ream it.")
    return {
        "edge_strain": edge,
        "work": work / 1000.0,
        "mean_force": work / stroke / 1000.0,
        "largest_force": v["peak_ratio"] * work / stroke / 1000.0,
        "edge_thickness": v["thickness"] / math.sqrt(ratio),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Force to flange a hole",
        version="1.0.0",
        summary="Work and mean punch force to widen a pilot hole into a collar, from the hardening curve of the sheet, and the strain at the edge.",
        keywords=(
            "hole flanging",
            "flanging force",
            "collar",
            "punch force",
            "翻边力",
            "翻孔",
            "内孔翻边",
            "凸模力",
        ),
        inputs=(
            Param(
                "pilot_diameter",
                "Diameter of the pilot hole.",
                unit="mm",
                symbol="d_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_diameter",
                "Diameter of the collar, to the middle of the wall.",
                unit="mm",
                symbol="d_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "strength_coefficient",
                "Strength coefficient K of the hardening curve.",
                unit="MPa",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("hardening_exponent", "Hardening exponent n.", symbol="n", hard_min=0.0, hard_max=1.0),
            Param(
                "friction_share",
                "Extra work for friction and bending.",
                symbol="f",
                required=False,
                default=0.0,
                default_reason="none; add it from a trial",
                hard_min=0.0,
            ),
            Param(
                "stroke",
                "Punch travel over which the hole is widened. Without it, half the growth of the diameter.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "peak_ratio",
                "Largest force over the mean force.",
                symbol="k",
                required=False,
                default=1.5,
                default_reason="rough value for a rounded punch; take it from a trial",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge_strain_limit",
                "True strain at which the edge tears.",
                symbol="ε_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("edge_strain", "True hoop strain at the edge.", "1", "ε_0"),
            Output("work", "Work of the stroke.", "J", "W"),
            Output("mean_force", "Mean force.", "kN", "F_m"),
            Output("largest_force", "Estimated largest force.", "kN", "F_x"),
            Output("edge_thickness", "Thickness at the edge of the collar.", "mm", "t_e"),
        ),
        formulas=(
            "ε(r) = ln(d_1/(2·r)), ε_0 = ln(d_1/d_0)",
            "W = (1 + f)·2·π·t·∫K·ε^(n+1)/(n + 1)·r dr",
            "F_m = W/s, F_x = k·F_m",
            "t_e = t·√(d_0/d_1)",
        ),
        assumptions=(
            "Every ring between the hole and the collar is stretched to the diameter of the collar by hoop tension alone.",
            "The wall is not ironed between punch and die.",
        ),
        limitations=(
            "The work is well founded, the largest force is not: it depends on the shape of the punch, so measure it once and keep the ratio.",
            "Ironing the collar takes much more force: add mechanical/Y-5208.",
        ),
        sources=(FLANGE_WORK,),
        related=(
            "mechanical/Y-5301",
            "mechanical/Y-5208",
            "mechanical/Y-5403",
        ),
        formula=_formula,
    )
)
