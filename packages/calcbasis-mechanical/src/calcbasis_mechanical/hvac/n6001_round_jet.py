"""mechanical/N-6001 — velocity, flow and throw of a round air jet."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._airjet import FLOW, SPEED, outlet_speed
from ._common import NPTEL_JETS, missing, scope_error

CALC_ID = "mechanical/N-6001"


def _formula(v, ctx):
    if (v["diameter"] is None) == (v["outlet_area"] is None):
        if v["diameter"] is None:
            raise missing(CALC_ID, "the size of the outlet is missing.", "Give diameter or outlet_area.")
        raise scope_error(CALC_ID, "diameter and area are both given.", "Give one of diameter and outlet_area.")
    area = v["outlet_area"] if v["diameter"] is None else math.pi * v["diameter"] ** 2 / 4.0
    speed, size, x = outlet_speed(CALC_ID, v, area), math.sqrt(area), v["distance"]
    core = 7.41 * size
    if x < core * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID,
            f"the point lies in the core of the jet, which is {core:.3g} m long.",
            "There the axis still has the velocity of the outlet. Take a greater distance.",
        )
    if v["end_velocity"] >= speed:
        raise scope_error(CALC_ID, "the outlet is not faster than the end velocity.", "Lower end_velocity.")
    axis, ratio = speed * core / x, 0.405 * x / size
    out = {
        "outlet_velocity": speed,
        "axis_velocity": axis,
        "velocity": axis / (1.0 + 57.5 * (v["radius"] / x) ** 2) ** 2,
        "flow_ratio": ratio,
        "jet_flow": 3600.0 * ratio * speed * area,
        "throw": speed * core / v["end_velocity"],
    }
    if v["wall_distance"] is not None:
        out["throw_share"] = out["throw"] / v["wall_distance"]
        if out["throw_share"] > 0.75 * (1.0 + 1e-9):
            ctx.warn("long_throw", "The throw is longer than three quarters of the way to the wall.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Round air jet: velocity, air flow and throw",
        version="1.0.0",
        summary=(
            "Velocity of a free round air jet at a distance from its outlet and beside its axis, the room air "
            "that it draws in, and its throw up to an end velocity."
        ),
        keywords=(
            "round air jet",
            "circular jet",
            "throw of an air outlet",
            "jet entrainment",
            "centerline velocity decay",
            "grille throw",
            "圆形射流",
            "自由射流",
            "送风射程",
            "轴心速度",
            "射流卷吸",
        ),
        inputs=(
            FLOW,
            SPEED,
            Param(
                "diameter",
                "Diameter of the outlet.",
                unit="m",
                symbol="d_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "outlet_area",
                "Area of the outlet, instead of its diameter.",
                unit="m**2",
                symbol="A_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param("distance", "Distance from the outlet.", unit="m", symbol="x", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "radius",
                "Distance from the axis of the jet.",
                unit="m",
                symbol="r",
                hard_min=0.0,
                default=0.0,
                default_reason="on the axis",
            ),
            Param(
                "end_velocity",
                "Velocity at the end of the throw.",
                unit="m/s",
                symbol="v_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=0.25,
                default_reason="usual end velocity",
            ),
            Param(
                "wall_distance",
                "Distance from the outlet to the opposite wall.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("outlet_velocity", "Velocity in the outlet.", "m/s", "v_0"),
            Output("axis_velocity", "Velocity on the axis at the distance.", "m/s", "v_x"),
            Output("velocity", "Velocity at the distance from the axis.", "m/s", "v_r"),
            Output("jet_flow", "Air that the jet carries at the distance.", "m**3/h", "V_x"),
            Output("flow_ratio", "Air in the jet over the air of the outlet.", "1", "n_x"),
            Output("throw", "Distance at which the axis has the end velocity.", "m", "X"),
            Output("throw_share", "Throw over the distance to the wall.", "1", "s_X"),
        ),
        formulas=(
            "A_0 = π·d_0²/4",
            "v_0 = v_s, or V/(3600·A_0)",
            "v_x = 7.41·v_0·√A_0/x",
            "v_r = v_x/(1 + 57.5·r²/x²)²",
            "n_x = 0.405·x/√A_0, V_x = 3600·n_x·v_0·A_0",
            "X = 7.41·v_0·√A_0/v_e",
            "s_X = X/L",
        ),
        assumptions=(
            "The jet has the temperature of the room and spreads freely, away from walls and other jets.",
            "A square or slightly oblong outlet counts as a round one of the same area.",
        ),
        limitations=(
            "The equations hold beyond the core of the jet, from 7.41·√A_0 on.",
            "A jet along a ceiling reaches about 1.4 times as far; vanes that spread the air shorten the throw.",
            "The jet should not reach further than about three quarters of the way to the wall.",
            "Real outlets differ: use the constants or the throw that the maker has measured.",
        ),
        sources=(NPTEL_JETS,),
        related=(
            "mechanical/N-6002",
            "mechanical/N-6003",
            "mechanical/N-6005",
        ),
        formula=_formula,
    )
)
