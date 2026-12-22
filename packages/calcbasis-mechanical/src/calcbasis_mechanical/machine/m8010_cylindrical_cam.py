"""mechanical/M-8010 — cylindrical (barrel) cam with a roller in a groove."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._cam import ANGLE, DIRECTION, LAW, LIFT, MOTION, POSITION, SPEED, position_of, stroke_of
from ._drive import positive
from ._motion import RPM

CALC_ID = "mechanical/M-8010"

UNROLLED = Source(
    title="Groove of a cylindrical cam, unrolled into a plane",
    license_status="own_derivation",
    note="On the unrolled cylinder of radius r the centre of the roller follows y = s(φ) over x = r·φ. Slope and curvature of "
    "this line give the pressure angle and the smallest radius.",
)


def _formula(v, ctx):
    x = position_of(CALC_ID, v)
    stroke = stroke_of(v)
    r, roller = v["mean_diameter"] / 2.0, v["roller_diameter"] / 2.0
    omega = v["speed"] * RPM
    s, s1, _, _ = stroke.at(x)
    slope, at = stroke.highest(lambda state, _: abs(state[1]) / r)

    def bend(state, _=0.0):
        return abs(state[2]) / r**2 / (1.0 + (state[1] / r) ** 2) ** 1.5

    sharp, _ = stroke.highest(bend)
    steepest = math.degrees(math.atan(slope))
    result = {
        "displacement": s,
        "circumferential_position": r * math.radians(v["position"]),
        "pressure_angle": math.degrees(math.atan(s1 / r)),
        "largest_pressure_angle": steepest,
        "largest_angle_position": at * v["cam_angle"],
        "roller_speed": omega * r / math.cos(math.atan(slope)) / roller / RPM,
    }
    if sharp > 0.0:
        result["smallest_path_radius"] = 1.0 / sharp
        if 1.0 / sharp <= roller * (1.0 + 1e-9):
            ctx.warn("undercut", "The groove bends more sharply than the roller, so one flank is undercut.")
    limit = v["allowable_angle"]
    if limit is not None:
        result["needed_diameter"] = 2.0 * r * slope / math.tan(math.radians(limit))
        if steepest > limit * (1.0 + 1e-9):
            ctx.warn("angle_too_large", f"The pressure angle of {steepest:.3g}° is above {limit:g}°.")
    if v["follower_force"] is not None:
        force = v["follower_force"]
        result["contact_force"] = force / math.cos(math.radians(steepest))
        result["side_force"] = force * slope
        result["torque"] = force * slope * r / 1000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cylindrical cam with roller",
        version="1.0.0",
        summary=(
            "Pressure angle, groove curvature, needed diameter and torque of a cylindrical cam whose follower moves along the axis."
        ),
        keywords=(
            "barrel cam",
            "drum cam",
            "cylindrical cam",
            "groove cam",
            "圆柱凸轮",
            "圆柱凸轮压力角",
            "沟槽凸轮",
        ),
        inputs=(
            LAW,
            LIFT,
            ANGLE,
            POSITION,
            positive("mean_diameter", "Diameter of the cam in the middle of the contact.", "mm", "D"),
            positive("roller_diameter", "Diameter of the roller.", "mm", "D_r"),
            SPEED,
            positive("allowable_angle", "Allowable pressure angle.", "deg", "α_zul", required=False, hard_max=80.0),
            positive("follower_force", "Largest force along the axis.", "N", "F", required=False),
            DIRECTION,
        ),
        outputs=(
            Output("displacement", "Lift at this position.", "mm", "s"),
            Output("circumferential_position", "Way along the unrolled circumference.", "mm", "x_u"),
            Output("pressure_angle", "Slope of the groove at this position.", "deg", "α"),
            Output("largest_pressure_angle", "Largest pressure angle in the stroke.", "deg", "α_max"),
            Output("largest_angle_position", "Cam angle at which it occurs.", "deg", "φ_α"),
            Output("needed_diameter", "Diameter at which the allowable pressure angle is just reached.", "mm", "D_req"),
            Output("smallest_path_radius", "Smallest radius of the unrolled path of the roller centre.", "mm", "ρ_min"),
            Output("contact_force", "Force square to the groove at the steepest place.", "N", "N"),
            Output("side_force", "Side force on the follower there.", "N", "F_q"),
            Output("torque", "Torque of the cam there, without friction.", "N*m", "T"),
            Output("roller_speed", "Highest speed of the roller on its pin.", "rpm", "n_r"),
        ),
        formulas=(
            "x_u = r·φ, r = D/2, tan α = s'/r, s' = ds/dφ, s'' = d²s/dφ²",
            "α_max = arctan(max |s'|/r), D_req = 2·max |s'|/tan α_zul",
            "ρ_min = min r²·(1 + (s'/r)²)^(3/2)/|s''| > D_r/2",
            "N = F/cos α_max, F_q = F·tan α_max, T = F_q·r",
            "n_r = n·D/(D_r·cos α_max)",
        ),
        assumptions=(
            "The roller rolls without sliding at the mean diameter, and the force acts at the steepest place.",
        ),
        limitations=(
            "A cylindrical roller slides a little, since the cam surface is faster at its outer end. Conical rollers avoid this.",
            "At the bottom of the groove the diameter is smaller and the angle larger.",
        ),
        sources=(UNROLLED, MOTION),
        related=("mechanical/M-8001", "mechanical/M-8007", "mechanical/M-8003"),
        formula=_formula,
    )
)
