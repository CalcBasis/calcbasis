"""mechanical/Y-3011 — through-feed rate in centreless grinding."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ROLL_FEED, one_of, scope_error

CALC_ID = "mechanical/Y-3011"


def _formula(v, ctx):
    around = math.pi * v["regulating_diameter"] * v["regulating_speed"]
    if one_of(CALC_ID, v, ("tilt_angle", "wanted_feed")) == "tilt_angle":
        tilt = math.radians(v["tilt_angle"])
    else:
        slope = v["wanted_feed"] / (v["feed_efficiency"] * around)
        if slope > math.sin(math.radians(45.0)):
            raise scope_error(CALC_ID, "this feed needs a tilt above 45°.", "Turn the regulating wheel faster.")
        tilt = math.asin(slope)
    if tilt > math.radians(8.0):
        ctx.warn("large_tilt", "This tilt is large for centreless grinding: check the range of the machine.")
    feed = v["feed_efficiency"] * around * math.sin(tilt)
    speed = around * math.cos(tilt)
    rpm = speed / (math.pi * v["work_diameter"])
    return {
        "feed_rate": feed,
        "tilt": math.degrees(tilt),
        "work_speed": speed / 1000.0,
        "work_rpm": rpm,
        "part_time": 60.0 * v["work_length"] / feed,
        "single_time": 60.0 * (v["work_length"] + v["wheel_width"]) / feed,
        "parts_per_hour": 60.0 * feed / (v["work_length"] * v["passes"]),
        "turns_in_wheel": rpm * v["wheel_width"] / feed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Through-feed rate in centreless grinding",
        version="1.0.0",
        summary="Through-feed rate, speed and turns of the work in centreless grinding from the regulating wheel and its tilt, or the tilt for a rate, with the time per part and the turns inside the wheels.",
        keywords=(
            "centreless grinding",
            "centerless",
            "through feed",
            "regulating wheel",
            "tilt angle",
            "无心磨",
            "贯穿进给",
            "导轮",
            "导轮倾角",
        ),
        inputs=(
            Param(
                "regulating_diameter",
                "Diameter of the regulating wheel.",
                unit="mm",
                symbol="D_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "regulating_speed",
                "Speed of the regulating wheel.",
                unit="rpm",
                symbol="n_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tilt_angle",
                "Tilt of the regulating wheel.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
            Param(
                "wanted_feed",
                "Through-feed rate wanted, to get the tilt.",
                unit="mm/min",
                symbol="v_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "feed_efficiency",
                "Real feed over the feed without slip.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="no slip",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "work_diameter", "Diameter of the work.", unit="mm", symbol="d_w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("work_length", "Length of one part.", unit="mm", symbol="l_w", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wheel_width",
                "Width of the grinding wheel.",
                unit="mm",
                symbol="b_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "passes",
                "Passes through the machine.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="one pass",
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("feed_rate", "Through-feed rate.", "mm/min", "v_f"),
            Output("tilt", "Tilt.", "deg", "θ_r"),
            Output("work_speed", "Surface speed of the work.", "m/min", "v_u"),
            Output("work_rpm", "Speed of the work.", "rpm", "n_w"),
            Output("part_time", "Time per part and pass in an unbroken row.", "s", "t_1"),
            Output("single_time", "Time for one part alone per pass.", "s", "t_s"),
            Output("parts_per_hour", "Parts per hour with all passes, in an unbroken row.", "1/hour", "N_h"),
            Output("turns_in_wheel", "Turns of a point of the work inside the wheel.", "1", "z_u"),
        ),
        formulas=(
            "v_f = η·π·D_r·n_r·sin θ",
            "v_u = π·D_r·n_r·cos θ, n_w = v_u/(π·d_w)",
            "t_1 = l_w/v_f, t_s = (l_w + b_s)/v_f",
            "z_u = n_w·b_s/v_f",
        ),
        assumptions=("The work turns with the regulating wheel without slip around it.",),
        limitations=(
            "The diameter of the regulating wheel is that at the contact with the work.",
            "Roundness depends on the height of the work above the centres, which is not covered.",
        ),
        sources=(ROLL_FEED,),
        related=(
            "mechanical/Y-3001",
            "mechanical/Y-3002",
        ),
        formula=_formula,
    )
)
