"""mechanical/Z-5111 — slipping and tipping of a load on a belt."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LOAD_BALANCE, G

CALC_ID = "mechanical/Z-5111"


def _formula(v, ctx):
    slope = math.radians(v["slope"])
    across, along = G * math.cos(slope), G * math.sin(slope)
    back, front = v["rear_base"] / v["height"], v["front_base"] / v["height"]
    out = {
        "slide_slope": math.degrees(math.atan(v["friction"])),
        "tip_slope": math.degrees(math.atan(back)),
        "start_slide": v["friction"] * across - along,
        "start_tip": back * across - along,
        "stop_slide": v["friction"] * across + along,
        "stop_tip": front * across + along,
    }
    out["start_limit"] = max(0.0, min(out["start_slide"], out["start_tip"]))
    out["stop_limit"] = max(0.0, min(out["stop_slide"], out["stop_tip"]))
    if out["start_limit"] == 0.0 or out["stop_limit"] == 0.0:
        ctx.warn("no_rest", "On this slope the load slides or tips even at steady speed.")
    if (v["acceleration"] or 0.0) > out["start_limit"] or (v["deceleration"] or 0.0) > out["stop_limit"]:
        ctx.warn("too_fast", "The load slides or tips while the belt starts or stops: use a softer ramp.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slipping and tipping of a load on a belt",
        version="1.0.0",
        summary="Steepest slope on which a box or a bottle neither slides nor tips, and the greatest acceleration and braking that it stands on a given slope.",
        keywords=(
            "box slides on belt",
            "load tips over",
            "incline limit",
            "friction on belt",
            "unit load stability",
            "件货打滑",
            "件货翻倒",
            "最大倾角",
            "起停加速度",
            "纸箱",
        ),
        inputs=(
            Param(
                "front_base",
                "Level distance from the centre of gravity to the front edge of the base.",
                unit="mm",
                symbol="e_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rear_base",
                "Level distance from the centre of gravity to the rear edge of the base.",
                unit="mm",
                symbol="e_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height of the centre of gravity above the belt.",
                unit="mm",
                symbol="h_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction",
                "Friction factor between load and belt.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "slope",
                "Slope of the belt, positive if the load is carried up.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="level conveyor",
                hard_min=-45.0,
                hard_max=45.0,
            ),
            Param(
                "acceleration",
                "Acceleration of the belt when it starts, for a check.",
                unit="m/s**2",
                symbol="a_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "deceleration",
                "Deceleration of the belt when it stops, for a check.",
                unit="m/s**2",
                symbol="a_2",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("slide_slope", "Slope at which the load starts to slide at steady speed.", "deg", "β_s"),
            Output("tip_slope", "Upward slope at which it tips over its rear edge at steady speed.", "deg", "β_t"),
            Output("start_slide", "Acceleration at which it slides on this slope.", "m/s**2", "a_s1"),
            Output("start_tip", "Acceleration at which it tips backwards.", "m/s**2", "a_t1"),
            Output("stop_slide", "Deceleration at which it slides forward.", "m/s**2", "a_s2"),
            Output("stop_tip", "Deceleration at which it tips forward.", "m/s**2", "a_t2"),
            Output(
                "start_limit",
                "Greatest acceleration, the smaller of both; 0 if it cannot rest here.",
                "m/s**2",
                "a_max1",
            ),
            Output("stop_limit", "Greatest deceleration; 0 if it cannot rest here.", "m/s**2", "a_max2"),
        ),
        formulas=(
            "β_s = atan(μ), β_t = atan(e_r/h_s)",
            "a_s1 = g·(μ·cos β − sin β), a_t1 = g·(e_r/h_s·cos β − sin β)",
            "a_s2 = g·(μ·cos β + sin β), a_t2 = g·(e_f/h_s·cos β + sin β)",
        ),
        assumptions=(
            "The load is rigid and does not rock.",
            "Friction at rest is the same in both directions.",
        ),
        limitations=(
            "Moisture, dust, oil or a worn belt lower the friction a lot, and joints and rollers shake the load: keep a clear distance from these limits.",
            "The friction factor is an input and should be measured with the real load and belt.",
        ),
        sources=(LOAD_BALANCE,),
        related=(
            "mechanical/Z-5403",
            "mechanical/Z-3103",
        ),
        formula=_formula,
    )
)
