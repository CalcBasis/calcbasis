"""mechanical/N-6002 — velocity, flow and throw of a slot jet."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_JETS, missing, scope_error

CALC_ID = "mechanical/N-6002"


DECAY, SPREAD = 2.40, 7.67


def _formula(v, ctx):
    width, x = v["slot_width"], v["distance"]
    if (v["linear_flow"] is None) == (v["supply_velocity"] is None):
        if v["linear_flow"] is None:
            raise missing(CALC_ID, "the air of the slot is missing.", "Give linear_flow or supply_velocity.")
        raise scope_error(CALC_ID, "flow and velocity are both given.", "Give one of linear_flow and supply_velocity.")
    speed = v["supply_velocity"] if v["linear_flow"] is None else v["linear_flow"] / width
    if speed > 60.0:
        raise scope_error(CALC_ID, f"the slot would blow at {speed:.0f} m/s.", "Check the flow and the width.")
    core = DECAY**2 * width
    if x < core * (1.0 - 1e-9):
        raise scope_error(
            CALC_ID,
            f"the point lies in the core of the jet, which is {core:.3g} m long.",
            "There the middle still has the velocity of the slot. Take a greater distance.",
        )
    if v["end_velocity"] >= speed:
        raise scope_error(CALC_ID, "the slot is not faster than the end velocity.", "Lower end_velocity.")
    middle, ratio = speed * math.sqrt(core / x), 2.0 * DECAY / SPREAD * math.sqrt(x / width)
    out = {
        "outlet_velocity": speed,
        "axis_velocity": middle,
        "velocity": middle * (1.0 - math.tanh(SPREAD * v["offset"] / x) ** 2),
        "flow_ratio": ratio,
        "jet_flow": ratio * speed * width,
        "throw": core * (speed / v["end_velocity"]) ** 2,
    }
    if v["wall_distance"] is not None:
        out["throw_share"] = out["throw"] / v["wall_distance"]
        if out["throw_share"] > 0.75 * (1.0 + 1e-9):
            ctx.warn("long_throw", "The throw is longer than three quarters of the way to the wall.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slot jet: velocity, air flow and throw",
        version="1.0.0",
        summary=(
            "Velocity of a flat air jet from a long slot at a distance from the outlet and beside its middle "
            "plane, the room air that it draws in, and its throw up to an end velocity."
        ),
        keywords=(
            "slot jet",
            "plane jet",
            "linear diffuser",
            "two-dimensional air jet",
            "slot diffuser throw",
            "jet entrainment",
            "条缝射流",
            "扁平射流",
            "条形风口",
            "平面射流",
            "条缝风口射程",
        ),
        inputs=(
            Param(
                "slot_width",
                "Effective width of the slot.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "linear_flow",
                "Air flow per metre of slot; or give the velocity.",
                unit="m**2/s",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "supply_velocity",
                "Air velocity in the slot, instead of the flow.",
                unit="m/s",
                symbol="v_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
                required=False,
            ),
            Param("distance", "Distance from the slot.", unit="m", symbol="x", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "offset",
                "Distance from the middle plane of the jet.",
                unit="m",
                symbol="y",
                hard_min=0.0,
                default=0.0,
                default_reason="in the middle plane",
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
                "Distance from the slot to the opposite wall.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("outlet_velocity", "Velocity in the slot.", "m/s", "v_0"),
            Output("axis_velocity", "Velocity in the middle plane at the distance.", "m/s", "v_x"),
            Output("velocity", "Velocity at the distance from the middle plane.", "m/s", "v_y"),
            Output("jet_flow", "Air that the jet carries per metre of slot.", "m**2/s", "q_x"),
            Output("flow_ratio", "Air in the jet over the air of the slot.", "1", "n_x"),
            Output("throw", "Distance at which the middle has the end velocity.", "m", "X"),
            Output("throw_share", "Throw over the distance to the wall.", "1", "s_X"),
        ),
        formulas=(
            "v_0 = v_s, or q/b",
            "v_x = 2.40·v_0·√(b/x)",
            "v_y = v_x·[1 − tanh²(7.67·y/x)]",
            "n_x = (2·2.40/7.67)·√(x/b), q_x = n_x·v_0·b",
            "X = b·(2.40·v_0/v_e)²",
            "s_X = X/L",
        ),
        assumptions=(
            "The jet has the temperature of the room and spreads freely.",
            "The slot is long: its ends do not count. The flow follows from the profile by integration.",
        ),
        limitations=(
            "The equations hold beyond the core of the jet, from 5.76·b on.",
            "Far away, a slot of finite length acts like a compact outlet and its jet slows down faster.",
            "The flow of slot diffusers is usually 0.023 to 0.062 m²/s (23 to 62 L/s per metre).",
            "Real outlets differ: use the constants or the throw that the maker has measured.",
        ),
        sources=(NPTEL_JETS,),
        related=(
            "mechanical/N-6001",
            "mechanical/N-6004",
            "mechanical/N-6009",
        ),
        formula=_formula,
    )
)
