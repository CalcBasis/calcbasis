"""mechanical/Y-2010 — centrifugal force of an eccentric workpiece."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CENTRIFUGAL, GRAVITY

CALC_ID = "mechanical/Y-2010"


def _formula(v, ctx):
    omega = 2.0 * math.pi * v["spindle_speed"] / 60.0
    unbalance = v["mass"] * v["eccentricity"]
    force = unbalance / 1000.0 * omega**2
    out = {
        "force": force,
        "unbalance": unbalance,
        "eccentric_speed": v["eccentricity"] * omega,
        "weight_ratio": force / (v["mass"] * GRAVITY),
    }
    if force > v["mass"] * GRAVITY:
        ctx.warn("above_weight", "The force is larger than the weight: the machine shakes unless it is balanced.")
    if v["weight_radius"] is not None:
        out["counterweight"] = unbalance / v["weight_radius"]
    if v["allowed_force"] is not None:
        out["allowed_speed"] = v["spindle_speed"] * math.sqrt(v["allowed_force"] / force)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Centrifugal force of an eccentric workpiece",
        version="1.0.0",
        summary="Centrifugal force of a workpiece or fixture whose centre of mass is off the spindle axis, the counterweight, the speed for an allowed force, and the product of eccentricity and speed.",
        keywords=(
            "eccentric turning",
            "unbalance",
            "counterweight",
            "centrifugal force",
            "faceplate",
            "偏心车削",
            "不平衡",
            "配重",
            "离心力",
            "花盘",
        ),
        inputs=(
            Param(
                "mass",
                "Mass that turns off centre, with its fixture.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Distance of its centre of mass from the axis.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("spindle_speed", "Spindle speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "weight_radius",
                "Radius at which a counterweight can be fixed.",
                unit="mm",
                symbol="r_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_force",
                "Force allowed on the spindle, to get the speed.",
                unit="N",
                symbol="F_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("force", "Centrifugal force.", "N", "F"),
            Output("unbalance", "Unbalance.", "kg*mm", "U"),
            Output("counterweight", "Mass of the counterweight.", "kg", "m_w"),
            Output("allowed_speed", "Speed at the force allowed.", "rpm", "n_a"),
            Output("eccentric_speed", "Eccentricity times angular speed.", "mm/s", "G"),
            Output("weight_ratio", "Force over the weight of the mass.", "1", "q"),
        ),
        formulas=(
            "F = m·e·ω², ω = 2·π·n/60",
            "m_w = m·e/r_w",
            "n_a = n·√(F_a/F)",
            "G = e·ω",
        ),
        assumptions=("The mass and the counterweight lie in one plane across the axis.",),
        limitations=(
            "Weights in another plane leave a couple that still shakes the spindle.",
            "The fixing of the counterweight must hold its own centrifugal force, which equals that of the part.",
        ),
        sources=(CENTRIFUGAL,),
        related=(
            "mechanical/Y-4201",
            "mechanical/Y-4202",
            "mechanical/Y-1005",
        ),
        formula=_formula,
    )
)
