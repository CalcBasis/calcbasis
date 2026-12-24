"""mechanical/K-6010 — mobile crane that drives with a load on its tires."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6010"


def _formula(v, ctx):
    base = v["wheelbase"]
    slope = math.radians(v["slope"])
    own = v["crane_mass"]
    load = v["load_factor"] * v["load_mass"]
    lift = GRAVITY * math.cos(slope)
    push = GRAVITY * math.sin(slope) + v["braking"]
    held = own * lift * v["crane_center"]
    ahead = load * lift * v["load_reach"]
    tilt = own * push * v["crane_height"] + load * push * v["head_height"]
    weight = (own + load) * lift
    front = (held + load * lift * (base + v["load_reach"]) + tilt) / base
    rear = weight - front
    side = load * lift * v["load_side"]
    result = {
        "front_axle": front,
        "rear_axle": rear,
        "empty_front": own * GRAVITY * v["crane_center"] / base,
        "empty_rear": own * GRAVITY * (1.0 - v["crane_center"] / base),
        "large_wheel": front / 2.0 + side / v["track"],
        "small_wheel": front / 2.0 - side / v["track"],
        "tire_load": (front / 2.0 + side / v["track"]) / v["tires"],
        "tipping_safety": own * lift * (base - v["crane_center"]) / (ahead + tilt) if ahead + tilt > 0.0 else None,
    }
    if rear < 0.0:
        ctx.warn("rear_lifts", "The rear axle lifts and the crane tips forward.")
    if result["small_wheel"] < 0.0:
        ctx.warn("wheel_lifts", "One front wheel lifts, because the load hangs too far to the side.")
    if v["tire_rating"] is not None:
        result["tire_use"] = 100.0 * result["tire_load"] / v["tire_rating"]
        if result["tire_use"] > 100.0:
            ctx.warn("tire_overloaded", "A front tire carries more than its rating.")
    return {k: x for k, x in result.items() if x is not None}


register(
    Calculation(
        id=CALC_ID,
        name="Mobile crane that drives with a load: axles and tires",
        version="1.0.0",
        summary="Axle loads, wheel loads and tire loads of a crane that carries a load over its front, with a downhill slope, braking and a load off center, and the safety against tipping forward.",
        keywords=(
            "pick and carry crane axle load",
            "mobile crane tire load driving with load",
            "crane tipping forward braking slope",
            "轮胎起重机 吊重行驶 轴荷",
            "吊重行驶 轮胎载荷",
            "汽车吊 带载行驶 稳定",
        ),
        inputs=(
            positive("crane_mass", "Mass of the crane.", "t", "m_c"),
            Param("crane_center", "Its center ahead of the rear axle.", unit="m", symbol="x_c", hard_min=0.0),
            optional_zero("crane_height", "Its center above the ground.", "m", "h_c", "left out"),
            positive("wheelbase", "Distance between the axles.", "m", "L"),
            positive("load_mass", "Mass of load and hook block.", "t", "m_Q"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param("load_reach", "Load ahead of the front axle.", unit="m", symbol="a_Q", hard_min=0.0),
            optional_zero("head_height", "Boom head above the ground.", "m", "h_Q", "left out"),
            optional_zero("load_side", "Load off the middle of the crane, to one side.", "m", "y_Q", "in the middle"),
            Param(
                "slope",
                "Downhill slope.",
                unit="deg",
                symbol="γ",
                default=0.0,
                default_reason="level ground",
                hard_min=0.0,
                hard_max=20.0,
            ),
            optional_zero("braking", "Braking.", "m/s**2", "a", "even speed"),
            positive("track", "Distance between the front wheels, middle to middle.", "m", "B"),
            positive("tires", "Tires on each side of the front axle.", None, "n"),
            positive("tire_rating", "Rating of a tire at this speed and pressure.", "kN", "P_a", required=False),
        ),
        outputs=(
            Output("front_axle", "Front axle load.", "kN", "R_v"),
            Output("rear_axle", "Rear axle load.", "kN", "R_h"),
            Output("empty_front", "Front axle load without load, at rest.", "kN", "R_v0"),
            Output("empty_rear", "Rear axle load without load, at rest.", "kN", "R_h0"),
            Output("large_wheel", "Load of the front wheel on the side of the load.", "kN", "P_1"),
            Output("small_wheel", "Load of the other front wheel.", "kN", "P_2"),
            Output("tire_load", "Largest load of one tire.", "kN", "P"),
            Output("tire_use", "This load over the rating.", "percent", "U"),
            Output("tipping_safety", "Safety against tipping over the front axle.", "1", "ν"),
        ),
        formulas=(
            "g_n = g·cos γ, g_t = g·sin γ + a, m = φ·m_Q",
            "M_t = g_t·(m_c·h_c + m·h_Q)",
            "R_v = [m_c·g_n·x_c + m·g_n·(L + a_Q) + M_t]/L, R_h = (m_c + m)·g_n − R_v",
            "P_1, P_2 = R_v/2 ± m·g_n·y_Q/B, P = P_1/n, U = P/P_a",
            "ν = m_c·g_n·(L − x_c)/(m·g_n·a_Q + M_t)",
            "R_v0 = m_c·g·x_c/L, R_h0 = m_c·g − R_v0",
        ),
        assumptions=(
            "The rear axle can rock freely, so the front axle takes the whole side moment.",
            "Forces from slope and braking on the load pull at the boom head.",
        ),
        limitations=(
            "Drive with a load only if the load chart of the crane has values for it.",
            "Tires get flatter under load, which tilts the crane forward and moves the load further out.",
            "Bends, holes and a swinging load make the loads larger. The dynamic factor can cover some of it.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-6001", "mechanical/K-7002", "mechanical/K-7003", "mechanical/K-7005"),
        formula=_formula,
    )
)
