"""mechanical/Y-2004 — deflection of a workpiece in turning."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BENDING, ring_inertia, scope_error

CALC_ID = "mechanical/Y-2004"


WORST = {"chuck": 1.0, "chuck_and_centre": 2.0 - math.sqrt(2.0), "between_centres": 0.5}


def _shape(support: str, s: float) -> float:
    """Deflection at the load over F·L³/(E·I); s is the place of the load over the length."""
    if support == "chuck":
        return s**3 / 3.0
    if support == "between_centres":
        return (s * (1.0 - s)) ** 2 / 3.0
    return s**3 * (1.0 - s) ** 2 * (4.0 - s) / 12.0


def _formula(v, ctx):
    length, support = v["length"], v["support"]
    if v["bore"] >= v["diameter"]:
        raise scope_error(CALC_ID, "the bore must be smaller than the diameter.", "Check the two diameters.")
    worst = WORST[support]
    s = worst if v["position"] is None else v["position"] / length
    if s > 1.0 or (s == 1.0 and support != "chuck"):
        raise scope_error(CALC_ID, "the tool must stand within the free length.", "Check position and length.")
    unit = length**3 / (v["elastic_modulus"] * 1000.0 * ring_inertia(v["diameter"], v["bore"]))
    give = unit * _shape(support, s)
    if v["length"] < 3.0 * v["diameter"]:
        ctx.warn("short_work", "The work is short: shear and the give of the chuck count for more than bending.")
    out = {
        "deflection": v["force"] * give,
        "diameter_error": 2.0 * v["force"] * give,
        "position": s * length,
        "largest_deflection": v["force"] * unit * _shape(support, worst),
        "worst_position": worst * length,
        "slenderness": length / v["diameter"],
        "stiffness": 1.0 / give,
    }
    if v["allowed_error"] is not None:
        out["largest_force"] = v["allowed_error"] / (2.0 * give)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a workpiece in turning",
        version="1.0.0",
        summary="Deflection of a shaft or tube under the passive force of the tool when held in a chuck, in a chuck with a centre, or between centres, the error of the diameter, the worst place along the length and the largest force for an allowed error.",
        keywords=(
            "workpiece deflection turning",
            "slender shaft turning",
            "diameter error",
            "tailstock",
            "between centres",
            "工件挠度",
            "细长轴车削",
            "直径误差",
            "顶尖",
            "让刀",
        ),
        inputs=(
            Param(
                "support",
                "How the work is held.",
                kind="choice",
                choices=("chuck", "chuck_and_centre", "between_centres"),
            ),
            Param(
                "force", "Force that bends the work, usually the passive force.", unit="N", symbol="F_p", hard_min=0.0
            ),
            Param("diameter", "Diameter of the work.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bore",
                "Bore of a tube.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="solid bar",
                hard_min=0.0,
            ),
            Param(
                "length",
                "Free length from the chuck, or between the centres.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "position",
                "Distance of the tool from the chuck or from one centre. Leave it out for the worst place.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the work material.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_error",
                "Allowed error of the diameter, for the largest force.",
                unit="mm",
                symbol="e_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("deflection", "Deflection of the work at the tool.", "mm", "δ"),
            Output("diameter_error", "Error of the diameter; the work comes out too thick.", "mm", "e"),
            Output("position", "Distance of the tool used.", "mm", "x"),
            Output("largest_deflection", "Deflection with the tool at the worst place.", "mm", "δ_max"),
            Output("worst_position", "Worst place of the tool.", "mm", "x_max"),
            Output("slenderness", "Length over diameter.", "1", "s_L"),
            Output("stiffness", "Force per deflection at the tool.", "N/mm", "k"),
            Output("largest_force", "Force that gives the allowed error at the tool.", "N", "F_a"),
        ),
        formulas=(
            "I = π·(D⁴ − d⁴)/64",
            "δ = F_p·x³/(3·E·I) (chuck)",
            "δ = F_p·x³·(L − x)²·(4·L − x)/(12·E·I·L³) (chuck and centre)",
            "δ = F_p·x²·(L − x)²/(3·E·I·L) (between centres)",
            "e = 2·δ, k = F_p/δ, F_a = k·e_a/2",
        ),
        assumptions=(
            "The chuck holds the work rigidly; a centre lets it tilt but not move.",
            "The diameter is the same over the whole length.",
        ),
        limitations=(
            "The give of chuck, centre, tool and slides is not included and adds to the error.",
            "The main cutting force bends the work as well, but along the surface, which hardly changes the diameter.",
        ),
        sources=(BENDING,),
        related=(
            "mechanical/Y-2001",
            "mechanical/Y-1107",
            "mechanical/Y-2007",
        ),
        formula=_formula,
    )
)
