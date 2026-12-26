"""mechanical/Z-9106 — wind speed that lifts or turns over an empty conveyor belt."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import WIND_FORCE, G

CALC_ID = "mechanical/Z-9106"


def _formula(v, ctx):
    if (v["guard_height"] is None) != (v["guard_coefficient"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the guard needs guard_height and guard_coefficient.", hint="Give both."
        )
    width = v["belt_width"] / 1000.0
    pressure = v["air_density"] * v["wind_speed"] ** 2 / 2.0
    lift = v["lift_coefficient"] * pressure * width
    weight = (v["belt_line_mass"] + v["load_line_mass"]) * G * math.cos(math.radians(v["slope"]))
    arm = 1.0 + 2.0 * v["lift_offset"]
    off = math.sqrt(2.0 * weight / (v["air_density"] * v["lift_coefficient"] * width))
    out = {
        "wind_pressure": pressure,
        "lift": lift,
        "holding_weight": weight,
        "lift_speed": off,
        "turn_speed": off / math.sqrt(arm),
        "safety": weight / (lift * arm),
        "hold_down": max(0.0, (lift * arm - weight) / 2.0),
    }
    if v["guard_height"] is not None:
        out["guard_force"] = v["guard_coefficient"] * pressure * v["guard_height"]
    if out["safety"] < 1.0 - 1e-9:
        ctx.warn("belt_turns", "This wind turns the belt over: it needs guards, hold downs or a parked load.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind speed that lifts or turns over an empty conveyor belt",
        version="1.0.0",
        summary="Wind speed at which an empty belt lifts off its idlers or turns over about its edge, the safety at a given wind, the hold down force it needs, and the wind force on a hood or wind guard.",
        keywords=(
            "wind on conveyor belt",
            "belt blown off",
            "belt lift",
            "wind guard",
            "conveyor hood",
            "hold down",
            "风掀",
            "翻带",
            "防风罩",
            "临界风速",
            "压带",
        ),
        inputs=(
            Param(
                "belt_line_mass",
                "Mass of the belt per length.",
                unit="kg/m",
                symbol="q_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_line_mass",
                "Mass of material on it per length.",
                unit="kg/m",
                symbol="q_G",
                required=False,
                default=0.0,
                default_reason="empty belt",
                hard_min=0.0,
            ),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="B", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "slope",
                "Slope of the conveyor.",
                unit="deg",
                symbol="δ",
                required=False,
                default=0.0,
                default_reason="level conveyor",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "wind_speed",
                "Gust speed of the wind at the height of the belt.",
                unit="m/s",
                symbol="v_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lift_coefficient",
                "Mean upward pressure on the belt over the dynamic pressure.",
                symbol="c_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "lift_offset",
                "Distance of the centre of the lift from the middle of the belt towards the wind, over the belt width.",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="even lift",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "air_density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ_a",
                required=False,
                default=1.25,
                default_reason="cool air at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "guard_height",
                "Height of a closed hood or guard that faces the wind.",
                unit="m",
                symbol="h_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "guard_coefficient",
                "Force coefficient of the guard.",
                symbol="c_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("wind_pressure", "Dynamic pressure of the wind.", "Pa", "p_w"),
            Output("lift", "Lift on the belt per length.", "N/m", "f_L"),
            Output("holding_weight", "Weight of belt and load square to the slope.", "N/m", "f_G"),
            Output("lift_speed", "Wind speed at which the belt lifts off.", "m/s", "v_L"),
            Output("turn_speed", "Wind speed at which it turns over about its lee edge.", "m/s", "v_T"),
            Output("safety", "Holding over driving moment about the lee edge at the given wind.", "1", "S"),
            Output("hold_down", "Force at the windward edge per length needed to keep the belt down.", "N/m", "f_H"),
            Output("guard_force", "Wind force on the guard per length.", "N/m", "f_W"),
        ),
        formulas=(
            "p_w = ρ_a·v_w²/2, f_L = c_L·p_w·B, f_G = (q_B + q_G)·g·cos δ",
            "v_L = √(2·f_G/(ρ_a·c_L·B)), v_T = v_L/√(1 + 2·e)",
            "f_H = f_L·(1/2 + e) − f_G/2 ≥ 0, f_W = c_f·p_w·h_g",
        ),
        assumptions=(
            "The belt lies free on its idlers. Its tension and stiffness, which help a little, are left out.",
            "Lift and weight act along a long piece of belt at the same time.",
        ),
        limitations=(
            "No code value for the lift coefficient was found. Take it from a wind tunnel test or an expert and keep a clear reserve.",
            "The return strand can be caught as well: check it with its own coefficient.",
        ),
        sources=(WIND_FORCE,),
        related=(
            "mechanical/Z-9104",
            "mechanical/L-1006",
        ),
        formula=_formula,
    )
)
