"""mechanical/Q-6112 — forces on duct supports from pressure and flow."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import JET_FORCE, circle

CALC_ID = "mechanical/Q-6112"


def _formula(v, ctx):
    if v["diameter"] is not None and v["width"] is None and v["height"] is None:
        area = circle(v["diameter"])
    elif v["diameter"] is None and v["width"] is not None and v["height"] is not None:
        area = v["width"] * v["height"] / 1e6
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give diameter, or width and height.",
            hint="One of the two sections, not both.",
        )
    flow = v["flow"] / 3600.0
    velocity = flow / area
    end = v["dynamic_factor"] * v["pressure"] * area
    straight = end + v["density"] * flow * velocity
    angle = math.radians(v["bend_angle"])
    if abs(v["pressure"]) > 20000.0:
        ctx.warn("high_pressure", "Above 20 kPa treat the duct as a pipe with its own rules.")
    return {
        "area": area,
        "velocity": velocity,
        "end_force": end,
        "straight_force": straight,
        "bend_force": 2.0 * straight * math.sin(0.5 * angle),
        "bend_force_along": straight * (1.0 - math.cos(angle)),
        "bend_force_across": straight * math.sin(angle),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Forces on duct supports from pressure and flow",
        version="1.0.0",
        summary="Force that the pressure and the flow put on the supports of a duct or on a fan at a flexible connector, a bend, a change of the section or a blind end, with its two components for a bend.",
        keywords=(
            "duct thrust",
            "flexible connector force",
            "bend thrust",
            "fan nozzle pull",
            "风道推力",
            "软接头推力",
            "弯头推力",
            "盲板力",
        ),
        inputs=(
            Param(
                "pressure",
                "Gauge pressure in the duct at the part; negative on the suction side.",
                unit="Pa",
                symbol="p",
            ),
            Param(
                "diameter",
                "Diameter of a round duct.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of a rectangular duct.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height of a rectangular duct.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Flow.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                default=0.0,
                default_reason="fan running against a closed damper",
                hard_min=0.0,
            ),
            Param(
                "density",
                "Density of the gas.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1.2,
                default_reason="standard air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bend_angle",
                "Angle by which the bend turns the flow.",
                unit="deg",
                symbol="θ",
                required=False,
                default=90.0,
                default_reason="usual bend",
                hard_min=0.0,
                hard_max=180.0,
            ),
            Param(
                "dynamic_factor",
                "Factor for pressure swings.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="steady pressure",
                hard_min=1.0,
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("area", "Free section.", "m**2", "A"),
            Output("velocity", "Velocity.", "m/s", "c"),
            Output("end_force", "Force on a blind end, and pull or push at a flexible connector.", "N", "F_p"),
            Output("straight_force", "Pressure force plus momentum flow in the section.", "N", "F_s"),
            Output("bend_force", "Force on a bend, outward along the middle of the angle when positive.", "N", "F_b"),
            Output(
                "bend_force_along", "Component of the bend force in the direction of the arriving flow.", "N", "F_x"
            ),
            Output("bend_force_across", "Component across it, away from the leaving flow.", "N", "F_y"),
        ),
        formulas=(
            "F_p = k·p·A",
            "F_s = k·p·A + ρ·Q·c",
            "F_b = 2·F_s·sin(θ/2), F_x = F_s·(1 − cos θ), F_y = F_s·sin θ",
        ),
        assumptions=(
            "The gas has the same density and velocity on both sides of the bend.",
            "The flexible connector carries no force itself.",
        ),
        limitations=(
            "Weight, wind, thermal expansion and stiffness of the connector come on top.",
            "A sudden stop of the flow can suck the duct in; check it against buckling.",
        ),
        sources=(JET_FORCE,),
        related=(
            "mechanical/Q-6004",
            "mechanical/Q-9304",
        ),
        formula=_formula,
    )
)
