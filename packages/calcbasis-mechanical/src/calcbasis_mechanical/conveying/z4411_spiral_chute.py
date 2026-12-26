"""mechanical/Z-4411 — speed of a load on a spiral chute."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SPIRAL_CHUTE, G

CALC_ID = "mechanical/Z-4411"


def _formula(v, ctx):
    slope, radius = math.radians(v["slope"]), v["radius"]
    drive = G * (math.sin(slope) - v["bed_friction"] * math.cos(slope))
    rub = v["guard_friction"] * math.cos(slope) ** 2 / radius  # 1/m
    way, start = v["height"] / math.sin(slope), v["first_speed"]
    out = {
        "turns": v["height"] / (2.0 * math.pi * radius * math.tan(slope)),
        "steepest_friction": math.tan(slope),
        "final_speed": math.sqrt(max(0.0, drive) / rub),
    }
    square = drive / rub + (start**2 - drive / rub) * math.exp(-2.0 * rub * way)
    if drive <= 0.0 and (square <= 0.0 or start == 0.0):
        ctx.warn("load_stops", "Friction on the bed holds the load: it stops on the chute.")
        out |= {"end_speed": 0.0, "guard_ratio": 0.0}
    else:
        end = math.sqrt(max(0.0, square))
        out["end_speed"] = end
        out["guard_ratio"] = end**2 * math.cos(slope) ** 2 / (G * radius)
        if drive > 0.0:
            # dv/dt = rub·(f² - v²): artanh below the final speed, arcoth above it
            aim = out["final_speed"]

            def stage(speed):
                return 0.5 * math.log((aim + speed) / abs(aim - speed)) if speed != aim else math.inf

            if start == aim:
                out["slide_time"] = way / aim
            else:
                # from the way and both speeds, without loss of digits close to the final speed
                early = math.log((aim + end) / (aim + start))
                out["slide_time"] = (early + rub * way) / (rub * aim)
    if v["load_height"] is not None and v["load_width"] is not None:
        tip = math.sqrt(G * radius * v["load_width"] / (2.0 * v["load_height"] * math.cos(slope)))
        out["tipping_speed"] = tip
        if out["end_speed"] > tip:
            ctx.warn("load_tips", "The load can tip outwards: the guard must reach above its centre of mass.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Speed of a load on a spiral chute",
        version="1.0.0",
        summary="Final speed of a carton or tote that slides down a spiral chute along its outer guard, the speed after a given height, the time, and the friction at which it stops.",
        keywords=(
            "spiral chute",
            "gravity spiral",
            "helical chute",
            "carton chute",
            "terminal speed",
            "螺旋滑槽",
            "螺旋滑道",
            "件货滑槽",
            "下滑速度",
            "终端速度",
        ),
        inputs=(
            Param(
                "slope",
                "Slope of the chute on the path of the load.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=80.0,
            ),
            Param("radius", "Radius of the path in plan.", unit="m", symbol="R", hard_min=0.0, hard_min_exclusive=True),
            Param("bed_friction", "Friction factor on the bed.", symbol="μ", hard_min=0.0, hard_max=2.0),
            Param(
                "guard_friction",
                "Friction factor on the outer guard.",
                symbol="μ_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "height",
                "Height through which the load slides.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_speed",
                "Speed at the start.",
                unit="m/s",
                symbol="v_0",
                required=False,
                default=0.0,
                default_reason="placed on the chute at rest",
                hard_min=0.0,
            ),
            Param(
                "load_height",
                "Height of the centre of mass of the load above the bed.",
                unit="mm",
                symbol="h_S",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_width",
                "Width of the load across the chute.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("final_speed", "Speed that the load tends to.", "m/s", "v_f"),
            Output("end_speed", "Speed after this height.", "m/s", "v_1"),
            Output("slide_time", "Time for this height.", "s", "t"),
            Output("turns", "Number of turns.", "1", "n"),
            Output("guard_ratio", "Force on the guard over the weight at the end speed.", "1", "k_g"),
            Output("steepest_friction", "Bed friction at which the load no longer slides.", "1", "μ_max"),
            Output(
                "tipping_speed",
                "Speed at which the load tips over its lower outer edge if the guard holds it only there.",
                "m/s",
                "v_K",
            ),
        ),
        formulas=(
            "v_f = √(g·R·(sin α − μ·cos α)/(μ_g·cos² α))",
            "v_1² = v_f² + (v_0² − v_f²)·exp(−2·μ_g·cos² α·s/R), s = H/sin α",
            "n = H/(2·π·R·tan α), k_g = v_1²·cos² α/(g·R)",
            "v_K = √(g·R·b/(2·h_S·cos α))",
        ),
        assumptions=(
            "The load is a small body on one radius, and the bed is level across.",
            "It runs along the outer guard all the way.",
        ),
        limitations=(
            "Long loads touch the guard with two corners and rub more.",
            "Friction of cardboard and plastic changes with humidity and wear: test the chute with the lightest and the smoothest load.",
        ),
        sources=(SPIRAL_CHUTE,),
        related=(
            "mechanical/Z-4404",
            "mechanical/Z-5111",
            "mechanical/Z-5408",
        ),
        formula=_formula,
    )
)
