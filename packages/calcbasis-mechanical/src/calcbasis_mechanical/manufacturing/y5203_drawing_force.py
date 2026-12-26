"""mechanical/Y-5203 — deep drawing force of a round cup."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BASRA_CUP, TUBE_WALL, scope_error

CALC_ID = "mechanical/Y-5203"


def _formula(v, ctx):
    blank, punch, thick = v["blank_diameter"], v["punch_diameter"], v["thickness"]
    if blank <= punch + 2.0 * thick:
        raise scope_error(CALC_ID, "the blank does not reach over the punch and the wall.", "Check the diameters.")
    ratio, relative = blank / punch, 100.0 * thick / blank
    force = math.pi * punch * thick * v["tensile_strength"] * (ratio - v["friction_constant"]) / 1000.0
    tearing = math.pi * (punch + thick) * thick * v["tensile_strength"] / 1000.0
    if ratio > 2.0:
        ctx.warn("ratio_too_large", "The draw ratio is above 2: draw the cup in several steps.")
    if relative < 1.0:
        ctx.warn("thin_sheet", "The sheet is thinner than 1 % of the blank: it wrinkles easily.")
    if force > tearing:
        ctx.warn("wall_tears", "The punch force is larger than the wall can carry.")
    total = force + (v["holding_force"] or 0.0)
    out = {
        "draw_ratio": ratio,
        "reduction": 100.0 * (1.0 - punch / blank),
        "relative_thickness": relative,
        "force": force,
        "tearing_force": tearing,
        "tearing_use": force / tearing,
        "total_force": total,
    }
    if v["height"] is not None:
        out["work_limit"] = total * v["height"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deep drawing force of a round cup",
        version="1.0.0",
        summary="Punch force of the first draw from the tensile strength and the draw ratio, with the force that tears the wall and the three quick checks on ratio, reduction and relative thickness.",
        keywords=(
            "deep drawing force",
            "punch force",
            "draw ratio",
            "cup drawing",
            "拉深力",
            "拉延力",
            "拉深比",
            "冲头力",
        ),
        inputs=(
            Param(
                "blank_diameter",
                "Diameter of the blank.",
                unit="mm",
                symbol="D_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "punch_diameter",
                "Diameter of the punch.",
                unit="mm",
                symbol="D_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the sheet.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "tensile_strength",
                "Tensile strength of the sheet.",
                unit="MPa",
                symbol="σ_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_constant",
                "Constant of the formula for friction and bending.",
                symbol="C",
                required=False,
                default=0.7,
                default_reason="value of the source",
                hard_max=1.0,
                hard_min=0.0,
            ),
            Param(
                "holding_force",
                "Force on the blank holder, to be added for a press with one slide.",
                unit="kN",
                symbol="F_h",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "height",
                "Depth of the cup, for the work.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("draw_ratio", "Draw ratio.", "1", "β"),
            Output("reduction", "Reduction of the diameter.", "percent", "r"),
            Output("relative_thickness", "Thickness over blank diameter.", "percent", "t_r"),
            Output("force", "Largest punch force.", "kN", "F"),
            Output("tearing_force", "Force at which the wall tears.", "kN", "F_max"),
            Output("tearing_use", "Punch force over tearing force.", "1", "u"),
            Output("total_force", "Punch force and holding force together.", "kN", "F_t"),
            Output("work_limit", "Upper bound of the work: the total force over the whole depth.", "kJ", "W"),
        ),
        formulas=(
            "F = π·D_p·t·σ_b·(D_b/D_p − C)",
            "F_max = π·(D_p + t)·t·σ_b, u = F/F_max",
            "β = D_b/D_p, r = 1 − D_p/D_b, t_r = t/D_b",
            "W = (F + F_h)·h",
        ),
        assumptions=(
            "Round cup with flat bottom, drawn cold in one step from a flat round blank.",
            "A blank holder prevents wrinkles.",
        ),
        limitations=(
            "The formula is an estimate for choosing the press; lubrication and radii change the force by a fifth or more.",
            "The largest force acts at about a third of the stroke, so the real work is below the bound given.",
        ),
        sources=(
            BASRA_CUP,
            TUBE_WALL,
        ),
        related=(
            "mechanical/Y-5204",
            "mechanical/Y-5206",
            "mechanical/Y-5207",
            "mechanical/Y-5201",
        ),
        formula=_formula,
    )
)
