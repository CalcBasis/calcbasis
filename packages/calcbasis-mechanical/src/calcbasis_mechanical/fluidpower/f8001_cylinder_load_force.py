"""mechanical/F-8001 — force an actuator needs to move a load."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS, NPTEL_CYLINDERS
from ._oil import positive

CALC_ID = "mechanical/F-8001"
GRAVITY = 9.80665


def _formula(v, ctx):
    weight = v["mass"] * GRAVITY / 1000.0
    angle = math.radians(v["slope_angle"])
    along = weight * math.sin(angle) * (1.0 if v["motion"] == "up" else -1.0)
    friction = v["friction_coefficient"] * weight * math.cos(angle)
    inertia = v["mass"] * v["acceleration"] / 1000.0
    steady = along + friction + v["external_force"]
    total = steady + inertia
    if min(total, steady) < 0.0:
        ctx.warn(
            "load_runs_ahead",
            "The load pulls in the direction of motion (negative force): the actuator has to hold it back. Use a "
            "counterbalance valve, mechanical/F-4108, or a throttle in the outlet, mechanical/F-4203.",
        )
    return {
        "required_force": total,
        "steady_force": steady,
        "weight_component": along,
        "friction_force": friction,
        "inertia_force": inertia,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Load force on a cylinder: weight, slope, friction and acceleration",
        version="1.0.0",
        summary=(
            "Force a hydraulic or pneumatic cylinder needs to move a mass along a level, sloped or vertical path: "
            "the weight along the path, friction, acceleration and an outside force. It is the load that goes into "
            "the sizing of the cylinder."
        ),
        keywords=(
            "load force",
            "cylinder load",
            "inclined plane",
            "friction force",
            "lifting force",
            "acceleration force",
            "resultant load",
            "负载力",
            "油缸负载",
            "斜面",
            "摩擦力",
            "惯性力",
            "提升力",
        ),
        inputs=(
            positive("mass", "Mass that is moved.", "kg", "m"),
            Param(
                "slope_angle",
                "Angle of the path to the horizontal: 0 level, 90 vertical.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "motion",
                "Direction along the slope: up or down. On a level path both give the same.",
                kind="choice",
                choices=("up", "down"),
                required=False,
                default="up",
                default_reason="lifting is the usual design case",
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient of the guide or the surface; the static one for starting.",
                symbol="μ",
                required=False,
                default=0.0,
                default_reason="no friction",
                hard_min=0.0,
                soft_max=1.0,
                range_reason="most guides and surfaces lie below 1",
            ),
            Param(
                "acceleration",
                "Acceleration in the direction of motion; negative when braking.",
                unit="m/s**2",
                symbol="a",
                required=False,
                default=0.0,
                default_reason="constant speed",
            ),
            Param(
                "external_force",
                "Other force against the motion, for example a cutting force; negative if it helps.",
                unit="kN",
                symbol="F_e",
                required=False,
                default=0.0,
                default_reason="none",
            ),
        ),
        outputs=(
            Output("required_force", "Force in the direction of motion, with acceleration.", "kN", "F"),
            Output("steady_force", "Force at constant speed.", "kN", "F_s"),
            Output("weight_component", "Weight along the path, positive against the motion.", "kN", "F_g"),
            Output("friction_force", "Friction of the guide.", "kN", "F_r"),
            Output("inertia_force", "Force for the acceleration.", "kN", "F_a"),
        ),
        formulas=(
            "F_g = ±m·g·sin θ (+ up, − down)",
            "F_r = μ·m·g·cos θ",
            "F_a = m·a",
            "F_s = F_g + F_r + F_e",
            "F = F_s + F_a",
        ),
        assumptions=("The force acts along the path and does not press the load onto the guide.", "g is 9.80665 m/s²."),
        limitations=(
            "Friction inside the cylinder belongs into its efficiency, see mechanical/F-3002.",
            "A cylinder at an angle to the path needs more force, see mechanical/F-3401.",
        ),
        sources=(MECHANICS, NPTEL_CYLINDERS),
        related=("mechanical/F-3006", "mechanical/F-3009", "mechanical/F-4108"),
        formula=_formula,
    )
)
