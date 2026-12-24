"""mechanical/R-5007 — Buckling of a concrete wall out of its plane (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE_GRADE,
    gb50010,
    jgj3,
    modulus_of_concrete,
    need_together,
)
from ._wall import (
    SCOPE_WALL,
)

CALC_ID = "mechanical/R-5007"


def _formula(v, ctx):
    kind, t = v["kind"], v["thickness"]
    height = v["storey_height"] * 1000.0
    factor = 1.0
    if kind != "single":
        if v["width"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {kind} needs width.",
                hint="Length of the flange on one side of the wall, or length of the web.",
            )
        rise, least = (
            (1.5 * height / v["width"], 0.20) if kind == "web_two_flanges" else (0.5 * height / v["width"], 0.25)
        )
        factor = max(1.0 / math.sqrt(1.0 + rise**2), least)
    modulus = modulus_of_concrete(v["concrete"])
    length = factor * height
    largest = modulus * t**3 / (10.0 * length**2)
    load = v["load"]
    result = {
        "largest_load": largest,
        "utilization": 100.0 * load / largest,
        "effective_height": length,
        "height_factor": factor,
        "least_thickness": (10.0 * load * length**2 / modulus) ** (1.0 / 3.0),
        "slenderness": length / t,
    }
    if load > largest * (1.0 + 1e-9):
        ctx.warn("buckles", "The wall is too thin for this load.")
    if need_together(
        CALC_ID,
        "Give both for the check of the whole wall, or none.",
        total_force=v["total_force"],
        inertia=v["inertia"],
    ):
        whole = 1.2 * modulus * v["inertia"] * 1e12 / height**2 / 1000.0
        result["whole_capacity"] = whole
        result["whole_utilization"] = 100.0 * v["total_force"] / whole
        if v["total_force"] > whole * (1.0 + 1e-9):
            ctx.warn("whole_wall_buckles", "The whole wall is too slender for its force.")
    elif kind in ("flange", "web_one_flange") and v["width"] < max(2.0 * t, 800.0):
        ctx.warn(
            "check_whole_wall",
            "A part this short holds the wall only a little. D.0.4 asks to check the whole wall: give total_force and inertia.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Buckling of a concrete wall out of its plane (JGJ 3)",
        version="1.0.0",
        summary="Effective height and largest vertical load of a concrete shear wall, or of a flange or web of it, against buckling out of its plane, with the check of the whole wall, to JGJ 3, Annex D.",
        keywords=(
            "wall stability",
            "buckling of wall",
            "effective height",
            "wall thickness",
            "墙体稳定",
            "剪力墙稳定",
            "计算长度系数",
            "附录D",
            "墙厚",
            "JGJ 3",
        ),
        inputs=(
            positive(
                "load", "Design vertical load at the top of the wall, spread evenly over its length.", "kN/m", "q"
            ),
            Param(
                "kind",
                "single: a straight wall held only by the floors. flange: a flange of a T, L, channel or I. web_one_flange: the web of a T. web_two_flanges: the web of a channel or I.",
                kind="choice",
                choices=("single", "flange", "web_one_flange", "web_two_flanges"),
            ),
            positive("storey_height", "Height of the storey.", "m", "h"),
            positive("thickness", "Thickness of this part of the wall.", "mm", "t"),
            positive(
                "width",
                "Length of the flange on one side of the web, or length of the web. Not for single.",
                "mm",
                "b_s",
                False,
            ),
            CONCRETE_GRADE,
            positive("total_force", "Design axial force of the whole wall, for the check of D.0.4.", "kN", "N", False),
            positive(
                "inertia", "Smaller moment of inertia of the whole section, for the check of D.0.4.", "m**4", "I", False
            ),
        ),
        outputs=(
            Output("largest_load", "Largest vertical load against buckling.", "kN/m", "q_u"),
            Output("utilization", "Load over largest load.", "percent", "η"),
            Output("effective_height", "Effective height.", "mm", "l_0"),
            Output("height_factor", "Effective height over storey height.", "1", "β"),
            Output("least_thickness", "Thickness at which the load is just carried.", "mm", "t_n"),
            Output("slenderness", "Effective height over thickness.", "1", "r_l"),
            Output(
                "whole_capacity",
                "Largest axial force of the whole wall. Only with total_force and inertia.",
                "kN",
                "N_u",
            ),
            Output("whole_utilization", "Axial force of the whole wall over that.", "percent", "η_w"),
        ),
        formulas=(
            "q_u = E_c·t³/(10·l_0²), l_0 = β·h, η = q/q_u",
            "single: β = 1.0",
            "flange and web with one flange: β = 1/√(1 + (h/(2·b_s))²) ≥ 0.25",
            "web with two flanges: β = 1/√(1 + (3·h/(2·b_s))²) ≥ 0.20",
            "t_n = (10·q·l_0²/E_c)^(1/3), r_l = l_0/t",
            "whole wall: N_u = 1.2·E_c·I/h², η_w = N/N_u",
        ),
        assumptions=("The floors hold the wall at its top and foot.",),
        limitations=(
            SCOPE_WALL,
            "The least thickness of the code is a separate rule (mechanical/R-5105).",
            "A long flange counts as held along the web only.",
        ),
        sources=(
            jgj3("Annex D", "Stability of walls."),
            gb50010("4.1.5", "Modulus of elasticity of concrete."),
        ),
        related=(
            "mechanical/R-5105",
            "mechanical/R-5102",
            "mechanical/R-4001",
        ),
        formula=_formula,
    )
)
