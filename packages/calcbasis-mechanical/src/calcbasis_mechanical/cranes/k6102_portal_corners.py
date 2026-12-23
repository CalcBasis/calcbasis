"""mechanical/K-6102 — corner loads of a slewing crane on a portal."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6102"


def _formula(v, ctx):
    gauge, base = v["gauge"], v["wheel_base"]
    fixed, upper = v["portal_mass"], v["upper_mass"]
    load = v["load_mass"]
    vertical = (fixed + upper + load) * GRAVITY
    swing = (upper * v["upper_center"] + load * v["load_radius"]) * GRAVITY
    turning = abs(swing) + v["upper_wind"] * v["wind_height"]
    even = vertical / 4.0
    part = turning / 2.0 * math.hypot(1.0 / gauge, 1.0 / base)
    along = v["travel_force"] * v["force_height"] / (2.0 * base)
    top, low = even + part + along, even - part - along
    result = {
        "vertical": vertical,
        "swing_moment": swing,
        "turning_moment": turning,
        "even_load": even,
        "largest_corner": top,
        "smallest_corner": low,
        "worst_angle": math.degrees(math.atan2(base, gauge)),
        "largest_wheel": top / v["wheels_per_corner"],
        "smallest_wheel": low / v["wheels_per_corner"],
    }
    if v["slew_angle"] is not None:
        turn = math.radians(v["slew_angle"])
        x = turning * math.cos(turn) / (2.0 * base)
        y = turning * math.sin(turn) / (2.0 * gauge)
        result |= {
            "front_left": even + along + x + y,
            "front_right": even + along + x - y,
            "rear_left": even - along - x + y,
            "rear_right": even - along - x - y,
        }
    if low < 0.0:
        ctx.warn(
            "corner_lifts",
            "A corner lifts off its rail during the turn. The loads of the others are then wrong too. Add ballast or a larger portal.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Portal slewing crane: corner and wheel loads",
        version="1.0.0",
        summary="Largest and smallest corner and wheel loads of a harbor or shipyard crane on a portal during a whole turn, and all four corners at one slewing angle.",
        keywords=(
            "portal slewing crane wheel load",
            "harbor crane corner load",
            "level luffing crane wheel load",
            "corner load slewing angle",
            "门座起重机 轮压",
            "门座起重机 腿压 回转",
            "港口起重机 支承反力",
        ),
        inputs=(
            positive("gauge", "Distance between the rails.", "m", "S"),
            positive("wheel_base", "Distance between the corners along a rail.", "m", "B"),
            positive("portal_mass", "Mass of the portal, with its center in the middle.", "t", "m_p"),
            positive("upper_mass", "Mass of all parts that slew, with counterweight.", "t", "m_u"),
            Param(
                "upper_center",
                "Their center from the slewing axis. Toward the load is positive, toward the counterweight negative.",
                unit="m",
                symbol="x_u",
            ),
            optional_zero(
                "load_mass",
                "Mass of load and hook, with the dynamic factor. Zero for the empty crane.",
                "t",
                "m_Q",
                "no load",
            ),
            optional_zero("load_radius", "Radius of the load.", "m", "R", "no load"),
            optional_zero(
                "upper_wind",
                "Wind force on the crane and the load, blowing the way the crane leans.",
                "kN",
                "W",
                "no wind",
            ),
            optional_zero("wind_height", "Height of this force above the rails.", "m", "h_W", "at the rails"),
            optional_zero(
                "travel_force", "Force along the rails, such as braking of the travel.", "kN", "F", "no braking"
            ),
            optional_zero("force_height", "Height of this force above the rails.", "m", "h_F", "at the rails"),
            Param(
                "wheels_per_corner",
                "Wheels at one corner, joined by equalizer beams.",
                symbol="n",
                default=1.0,
                default_reason="one wheel",
                hard_min=1.0,
            ),
            Param(
                "slew_angle",
                "Slewing angle for the four single corners. 0 is along the rails to the front, 90° to the left rail.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=-360.0,
                hard_max=360.0,
            ),
        ),
        outputs=(
            Output("vertical", "Weight of the whole crane with load.", "kN", "V"),
            Output("swing_moment", "Moment of upper part and load. Positive: toward the load.", "kN*m", "M_s"),
            Output("turning_moment", "The same with wind, without sign.", "kN*m", "M"),
            Output("even_load", "Corner load without any moment.", "kN", "R_0"),
            Output("largest_corner", "Largest corner load during a turn.", "kN", "R_max"),
            Output("smallest_corner", "Smallest corner load during a turn. Negative: the corner lifts.", "kN", "R_min"),
            Output("worst_angle", "Slewing angle of the worst case, from the direction of the rails.", "deg", "φ_w"),
            Output("largest_wheel", "Largest wheel load.", "kN", "P_max"),
            Output("smallest_wheel", "Smallest wheel load.", "kN", "P_min"),
            Output("front_left", "Front left corner at the slewing angle.", "kN", "R_FL"),
            Output("front_right", "Front right corner at the slewing angle.", "kN", "R_FR"),
            Output("rear_left", "Rear left corner at the slewing angle.", "kN", "R_RL"),
            Output("rear_right", "Rear right corner at the slewing angle.", "kN", "R_RR"),
        ),
        formulas=(
            "V = (m_p + m_u + m_Q)·g, M_s = (m_u·x_u + m_Q·R)·g",
            "M = |M_s| + W·h_W, R_0 = V/4",
            "R_max, R_min = R_0 ± [M/2·√(1/S² + 1/B²) + F·h_F/(2·B)]",
            "φ_w = atan(B/S)",
            "R = R_0 ± M·cos φ/(2·B) ± M·sin φ/(2·S) ± F·h_F/(2·B)",
            "P_max = R_max/n, P_min = R_min/n",
        ),
        assumptions=(
            "The slewing axis stands in the middle of the portal.",
            "The portal is stiff, the four corners are alike and all touch the rails.",
            "The angle at a corner turns with the lean of the crane, not with the jib, when the counterweight side is heavier.",
        ),
        limitations=(
            "A stiff portal on an uneven track can load two opposite corners much more.",
            "Portals with three legs or with one hinged leg share the load in another way.",
            "Safety against tipping has its own page.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-3411",
            "mechanical/K-6001",
            "mechanical/K-8001",
            "mechanical/K-3306",
            "mechanical/K-7002",
        ),
        formula=_formula,
    )
)
