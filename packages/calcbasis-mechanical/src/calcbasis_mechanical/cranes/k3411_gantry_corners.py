"""mechanical/K-3411 — corner and wheel loads of a gantry crane."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3411"


def _formula(v, ctx):
    span, base = v["span"], v["wheel_base"]
    along = v["travel_wind"] * v["wind_height"] + v["travel_force"] * v["force_height"]
    across = v["cross_force"] * v["cross_height"]

    def corner(left: int, front: int) -> float:
        total = 0.0
        for force, x, y in (
            (v["crane_weight"], v["weight_x"], v["weight_y"]),
            (v["trolley_load"], v["trolley_x"], v["trolley_y"]),
        ):
            rail = 1.0 - x / span if left else x / span
            total += force * rail * (0.5 + front * y / base)
        total += (-1.0 if left else 1.0) * across / span / 2.0
        return total + front * along / base / 2.0

    corners = {
        "left_front": corner(1, 1),
        "left_rear": corner(1, -1),
        "right_front": corner(0, 1),
        "right_rear": corner(0, -1),
    }
    largest, smallest = max(corners.values()), min(corners.values())
    if smallest < 0.0:
        ctx.warn(
            "corner_lifts",
            "A corner lifts off its rail. The loads of the others are then wrong too. Add ballast or a longer wheel base.",
        )
    return corners | {
        "largest_corner": largest,
        "smallest_corner": smallest,
        "largest_wheel": largest / v["wheels_per_corner"],
        "left_leg": corners["left_front"] + corners["left_rear"],
        "right_leg": corners["right_front"] + corners["right_rear"],
        "travel_moment": along,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gantry crane: corner and wheel loads",
        version="1.0.0",
        summary="Vertical loads at the four corners of a gantry crane from its weight, the trolley, wind and braking, and the largest wheel load.",
        keywords=(
            "gantry crane wheel load",
            "gantry crane corner load",
            "portal crane leg reaction",
            "gantry crane wind braking",
            "门式起重机 轮压",
            "龙门吊 支腿反力",
            "门式起重机 风载荷 制动",
        ),
        inputs=(
            positive("span", "Distance between the rails.", "m", "S"),
            positive("wheel_base", "Distance between the front and rear corner of one leg.", "m", "B"),
            positive("crane_weight", "Weight of the crane without trolley.", "kN", "G"),
            positive("weight_x", "Center of this weight from the left rail.", "m", "x_G"),
            Param(
                "weight_y",
                "The same along the rail, from the middle of the wheel base. Forward is positive.",
                unit="m",
                symbol="y_G",
                default=0.0,
                default_reason="in the middle",
            ),
            positive("trolley_load", "Weight of trolley and load, with the dynamic factor.", "kN", "P"),
            Param(
                "trolley_x",
                "Trolley from the left rail. Negative on a left overhang, more than the span on a right one.",
                unit="m",
                symbol="x_P",
            ),
            Param(
                "trolley_y",
                "The same along the rail, from the middle of the wheel base. Forward is positive.",
                unit="m",
                symbol="y_P",
                default=0.0,
                default_reason="in the middle",
            ),
            optional_zero("travel_wind", "Wind force along the rails, pushing forward.", "kN", "W", "no wind"),
            optional_zero("wind_height", "Height of this wind force above the rail.", "m", "h_W", "at the rail"),
            optional_zero(
                "travel_force", "Inertia force along the rails from braking, pushing forward.", "kN", "F", "no braking"
            ),
            optional_zero("force_height", "Height of the inertia force above the rail.", "m", "h_F", "at the rail"),
            Param(
                "cross_force",
                "Horizontal force across the rails, toward the right rail. Negative: toward the left.",
                unit="kN",
                symbol="C",
                default=0.0,
                default_reason="none",
            ),
            optional_zero("cross_height", "Height of the force across the rails.", "m", "h_C", "at the rail"),
            Param(
                "wheels_per_corner",
                "Wheels at one corner, joined by equalizer beams.",
                symbol="n",
                default=1.0,
                default_reason="one wheel",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("left_front", "Load of the left front corner.", "kN", "R_LF"),
            Output("left_rear", "Load of the left rear corner.", "kN", "R_LR"),
            Output("right_front", "Load of the right front corner.", "kN", "R_RF"),
            Output("right_rear", "Load of the right rear corner.", "kN", "R_RR"),
            Output("largest_corner", "Largest corner load.", "kN", "R_max"),
            Output("smallest_corner", "Smallest corner load. Negative: the corner lifts.", "kN", "R_min"),
            Output("largest_wheel", "Largest wheel load.", "kN", "P_w"),
            Output("left_leg", "Load of both left corners.", "kN", "R_L"),
            Output("right_leg", "Load of both right corners.", "kN", "R_R"),
            Output("travel_moment", "Tipping moment along the rails.", "kN*m", "M_t"),
        ),
        formulas=(
            "a = 1 − x/S for the left rail, a = x/S for the right rail",
            "M_t = W·h_W + F·h_F",
            "R = G·a_G·(1/2 ± y_G/B) + P·a_P·(1/2 ± y_P/B) ± M_t/(2·B) ± C·h_C/(2·S)",
            "P_w = R_max/n",
        ),
        assumptions=(
            "Both legs carry the same share of the tipping moment along the rails.",
            "The equalizer beams give every wheel of a corner the same load.",
            "All four corners touch the rails: the crane is soft enough, or the track is even.",
        ),
        limitations=(
            "Spreading of the legs under load gives side forces on the rails. See the page for gantry frames.",
            "A stiff crane on an uneven track can load two opposite corners much more.",
            "Side forces from skewing are not included.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-3402",
            "mechanical/K-3405",
            "mechanical/K-3305",
            "mechanical/K-3306",
            "mechanical/K-7002",
        ),
        formula=_formula,
    )
)
