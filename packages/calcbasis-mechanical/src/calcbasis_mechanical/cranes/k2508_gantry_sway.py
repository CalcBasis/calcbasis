"""mechanical/K-2508 — sideways movement of a gantry frame."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DYNAMICS, STATICS, positive

CALC_ID = "mechanical/K-2508"


def _formula(v, ctx):
    height, force = v["height"], v["side_force"]
    beam = v["elastic_modulus"] * v["girder_inertia"] * 0.01 / v["span"]  # kN·m
    leg = v["elastic_modulus"] * v["leg_inertia"] * 0.01 / height
    if v["legs"] == "one_stiff":
        soft = height**2 * (1.0 / leg + 1.0 / beam) / 3.0
        corner, foot = force * height, 0.0
    elif v["legs"] == "two_stiff":
        soft = height**2 * (2.0 / leg + 1.0 / beam) / 12.0
        corner, foot = force * height / 2.0, 0.0
    else:
        soft = height**2 / (12.0 * leg) * (2.0 * leg + 3.0 * beam) / (leg + 6.0 * beam)
        turn = 3.0 * leg * force * soft / (height * (2.0 * leg + 3.0 * beam))
        corner = 6.0 * beam * turn
        foot = force * height / 2.0 - corner
    move = force * soft
    result = {
        "movement": move * 1000.0,
        "ratio": height / move,
        "stiffness": 0.001 / soft,
        "corner_moment": corner,
        "foot_moment": foot,
    }
    if v["moving_mass"] is not None:
        result["frequency"] = math.sqrt(1.0 / (soft * v["moving_mass"])) / (2.0 * math.pi)
        result["period"] = 1.0 / result["frequency"]
    if v["least_ratio"] is not None and result["ratio"] < v["least_ratio"]:
        ctx.warn("too_soft", "The frame moves sideways more than the limit allows.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Sideways movement of a gantry crane frame",
        version="1.0.0",
        summary="Sideways movement, stiffness and sway frequency of a gantry frame when the trolley starts or brakes, with one stiff leg, two stiff legs, or fixed feet.",
        keywords=(
            "gantry frame sway stiffness",
            "portal frame horizontal displacement trolley braking",
            "gantry crane side movement",
            "门架 水平位移 起升平面",
            "门式起重机 侧移 刚度",
            "门架 水平刚度 小车制动",
        ),
        inputs=(
            Param(
                "legs",
                "One stiff leg and one hinged leg (one_stiff), two stiff legs with hinged feet (two_stiff), or two stiff legs with fixed feet (fixed_feet).",
                kind="choice",
                choices=("one_stiff", "two_stiff", "fixed_feet"),
            ),
            positive("side_force", "Force at the girder, along it.", "kN", "F"),
            positive("span", "Distance between the legs.", "m", "l"),
            positive("height", "Height of the legs up to the girder axis.", "m", "h"),
            positive("girder_inertia", "Second moment of area of the girder.", "cm**4", "I_b"),
            positive("leg_inertia", "Second moment of area of a stiff leg in the plane of the frame.", "cm**4", "I_c"),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E"),
            positive("moving_mass", "Mass that sways: girder, trolley, part of the legs.", "t", "m", required=False),
            positive("least_ratio", "Least ratio of height to movement, from your code.", None, "r", required=False),
        ),
        outputs=(
            Output("movement", "Sideways movement of the girder.", "mm", "u"),
            Output("ratio", "Height over this movement.", "1", "n"),
            Output("stiffness", "Side stiffness of the frame.", "kN/mm", "k"),
            Output("corner_moment", "Moment at the corner of a stiff leg.", "kN*m", "M_e"),
            Output("foot_moment", "Moment at a fixed foot.", "kN*m", "M_f"),
            Output("frequency", "Natural frequency of the sway.", "Hz", "f"),
            Output("period", "Time of one sway.", "s", "T"),
        ),
        formulas=(
            "k_b = E·I_b/l, k_c = E·I_c/h",
            "One stiff leg: u = F·h²/3·(1/k_c + 1/k_b), M_e = F·h",
            "Two stiff legs: u = F·h²/12·(2/k_c + 1/k_b), M_e = F·h/2",
            "Fixed feet: u = F·h²/(12·k_c)·(2·k_c + 3·k_b)/(k_c + 6·k_b)",
            "Fixed feet: M_e = 18·k_b·k_c·u/[h·(2·k_c + 3·k_b)], M_f = F·h/2 − M_e",
            "k = F/u, n = h/u, f = √(k/m)/(2·π), T = 1/f",
        ),
        assumptions=(
            "Both stiff legs are the same. The feet do not slide along the ground.",
            "Shear and shortening of the parts are left out, and the load does not swing.",
        ),
        limitations=(
            "The weight on the frame makes the movement a little larger. Check this for tall and slim legs.",
            "Lattice legs and girders are softer, because their diagonals stretch as well.",
        ),
        sources=(STATICS, DYNAMICS),
        related=("mechanical/K-3410", "mechanical/K-3402", "mechanical/K-1201", "mechanical/K-2506"),
        formula=_formula,
    )
)
