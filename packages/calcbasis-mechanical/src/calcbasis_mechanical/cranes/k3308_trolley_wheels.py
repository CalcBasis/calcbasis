"""mechanical/K-3308 — wheel loads of a crane trolley."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3308"


def _formula(v, ctx):
    base, gauge = v["wheel_base"], v["trolley_gauge"]
    own = v["trolley_mass"] * GRAVITY
    load = v["dynamic_factor"] * v["load_mass"] * GRAVITY
    shift = v["travel_force"] * v["force_height"] / base

    def wheel(front: int, left: int) -> float:
        total = 0.0
        for force, x, y in (
            (own, v["trolley_x"], v["trolley_y"]),
            (load, v["hook_x"], v["hook_y"]),
        ):
            total += force * (0.5 + front * x / base) * (0.5 + left * y / gauge)
        return total + front * shift / 2.0

    wheels = {
        "front_left": wheel(1, 1),
        "front_right": wheel(1, -1),
        "rear_left": wheel(-1, 1),
        "rear_right": wheel(-1, -1),
    }
    largest, smallest = max(wheels.values()), min(wheels.values())
    if smallest < -1e-9 * (own + load):
        ctx.warn("wheel_lifts", "A trolley wheel lifts off its rail. The trolley can tip over, so change the layout.")
    left = wheels["front_left"] + wheels["rear_left"]
    return {
        "largest_wheel_load": largest,
        "smallest_wheel_load": smallest,
        **wheels,
        "left_rail": left,
        "right_rail": own + load - left,
        "uneven": 100.0 * (4.0 * largest / (own + load) - 1.0),
    }


def _offset(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="m", symbol=symbol, default=0.0, default_reason="in the middle")


register(
    Calculation(
        id=CALC_ID,
        name="Crane trolley wheel loads with an offset hook",
        version="1.0.0",
        summary="Loads of the four wheels of a crane trolley from its own mass and the load, with a centre of mass and a hook away from the middle and with a braking force.",
        keywords=(
            "trolley wheel load crane",
            "crab wheel load",
            "offset hook trolley",
            "hoist trolley wheel reaction",
            "小车轮压",
            "起重小车 轮压 偏心",
            "吊钩偏置 轮压",
        ),
        inputs=(
            positive("trolley_mass", "Mass of the trolley without the load.", "t", "m_t"),
            Param(
                "load_mass",
                "Mass of the load with hook block and lifting gear. Zero gives the empty trolley.",
                unit="t",
                symbol="m_Q",
                hard_min=0.0,
            ),
            Param(
                "dynamic_factor",
                "Factor on the load for hoisting, from the crane code.",
                unit="1",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("wheel_base", "Distance of the axles, along the travel.", "m", "w"),
            positive("trolley_gauge", "Distance of the trolley rails.", "m", "k"),
            _offset("trolley_x", "Centre of mass of the trolley in front of the middle of the axles.", "x_t"),
            _offset("trolley_y", "Centre of mass of the trolley to the left of the middle of the rails.", "y_t"),
            _offset("hook_x", "Rope pull of the load in front of the middle of the axles.", "x_Q"),
            _offset("hook_y", "Rope pull of the load to the left of the middle of the rails.", "y_Q"),
            Param(
                "travel_force",
                "Inertia force along the rails, forward: positive when a trolley that runs forward brakes.",
                unit="kN",
                symbol="F",
                default=0.0,
                default_reason="steady travel",
            ),
            optional_zero("force_height", "Height of this force above the rail.", "m", "h", "not counted"),
        ),
        outputs=(
            Output("largest_wheel_load", "Largest load of one wheel.", "kN", "P_max"),
            Output("smallest_wheel_load", "Smallest load of one wheel.", "kN", "P_min"),
            Output("front_left", "Load of the front left wheel.", "kN", "P_FL"),
            Output("front_right", "Load of the front right wheel.", "kN", "P_FR"),
            Output("rear_left", "Load of the rear left wheel.", "kN", "P_RL"),
            Output("rear_right", "Load of the rear right wheel.", "kN", "P_RR"),
            Output("left_rail", "Load on the left girder.", "kN", "R_L"),
            Output("right_rail", "Load on the right girder.", "kN", "R_R"),
            Output("uneven", "Largest wheel load above the mean.", "percent", "δ"),
        ),
        formulas=(
            "G = m_t·g, Q = φ·m_Q·g",
            "P(±, ±) = G·(1/2 ± x_t/w)·(1/2 ± y_t/k) + Q·(1/2 ± x_Q/w)·(1/2 ± y_Q/k) ± F·h/(2·w)",
            "R_L = P_FL + P_RL, R_R = P_FR + P_RR",
            "δ = 4·P_max/(G + Q) − 1",
        ),
        assumptions=(
            "Each load goes to the axles and to the rails by the lever rule, as in a frame that can twist and follows the rails.",
            "The load hangs still, so its pull is vertical.",
        ),
        limitations=(
            "A stiff frame on uneven rails can rest on three wheels. Its largest wheel load is then higher.",
            "Skewing, wind and the forces across the rails are not included.",
            "For a trolley with more than four wheels, share each corner among its wheels with the page for equalizer beams.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-3305", "mechanical/K-3306", "mechanical/K-3405"),
        formula=_formula,
    )
)
