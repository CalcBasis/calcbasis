"""mechanical/Z-5408 — force on a conveyor stop."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IMPACT, G, one_of, scope_error

CALC_ID = "mechanical/Z-5408"


def _formula(v, ctx):
    mass, slope = v["load_mass"], math.radians(v["slope"])
    motion = mass * v["speed"] ** 2 / 2.0
    push = mass * G * (v["push_friction"] * math.cos(slope) + math.sin(slope))
    if push < 0.0:
        raise scope_error(CALC_ID, "the load would stop on the slope by itself.", "Give a level or falling conveyor.")
    if one_of(CALC_ID, v, ("stroke", "stiffness")) == "stroke":
        way = v["stroke"] / 1000.0
        force = (motion + push * way) / (v["damper_efficiency"] * way)
    else:
        stiffness = 1000.0 * v["stiffness"]
        way = (push + math.sqrt(push**2 + 2.0 * stiffness * motion)) / stiffness
        force = stiffness * way
    total = motion + push * way
    out = {
        "motion_energy": motion,
        "push_force": push,
        "total_energy": total,
        "stop_force": force,
        "way": 1000.0 * way,
        "deceleration": (force - push) / mass,
    }
    if v["stops_per_hour"] is not None:
        out["hourly_energy"] = total * v["stops_per_hour"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Force on a conveyor stop",
        version="1.0.0",
        summary="Energy and force when a moving load, or a queue of loads, runs against a stop with a damper or a spring while the conveyor keeps pushing.",
        keywords=(
            "conveyor stop force",
            "blade stop",
            "pallet end stop",
            "shock absorber",
            "impact of a box",
            "挡停器",
            "阻挡器",
            "冲击力",
            "缓冲器",
            "止挡",
        ),
        inputs=(
            Param(
                "load_mass",
                "Mass of the loads that are stopped together.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed at the stop.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "push_friction",
                "Friction factor of belt, chains or rollers that keep running under the load.",
                symbol="μ",
                required=False,
                default=0.0,
                default_reason="drive off or free rollers",
                hard_min=0.0,
            ),
            Param(
                "slope",
                "Slope, positive if the load runs downhill against the stop.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="level conveyor",
                hard_min=-45.0,
                hard_max=45.0,
            ),
            Param(
                "stroke",
                "Stroke of a damper. Give this or the stiffness.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "damper_efficiency",
                "Mean force of the damper over its largest force.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="constant force",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "stiffness",
                "Stiffness of an elastic stop.",
                unit="N/mm",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stops_per_hour",
                "Stops per hour, for the heat in the damper.",
                unit="1/hour",
                symbol="q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("motion_energy", "Energy of motion.", "J", "E_k"),
            Output("push_force", "Force that keeps pushing during the stop.", "N", "F_p"),
            Output("total_energy", "Energy that the stop takes up.", "J", "E"),
            Output("stop_force", "Largest force on the stop.", "N", "F"),
            Output("way", "Way of the stop.", "mm", "x"),
            Output("deceleration", "Largest deceleration of the load.", "m/s**2", "a"),
            Output("hourly_energy", "Energy per hour.", "kJ", "E_h"),
        ),
        formulas=(
            "E_k = m·v²/2, F_p = m·g·(μ·cos β + sin β)",
            "E = E_k + F_p·x",
            "damper: x = s, F = E/(η·s)",
            "spring: x = (F_p + √(F_p² + 2·k·E_k))/k, F = k·x",
            "a = (F − F_p)/m",
        ),
        assumptions=(
            "The load is rigid; a soft load gives a smaller force.",
            "The conveyor pushes with full friction during the whole stop.",
        ),
        limitations=(
            "Real dampers do not reach a constant force: take the efficiency from the maker.",
            "Without damper and spring the force depends on the stiffness of frame and load; measure or estimate it, it is not zero way.",
            "Check that the load does not tip over the stop.",
        ),
        sources=(IMPACT,),
        related=(
            "mechanical/Z-5304",
            "mechanical/Z-5111",
            "mechanical/Z-5311",
        ),
        formula=_formula,
    )
)
