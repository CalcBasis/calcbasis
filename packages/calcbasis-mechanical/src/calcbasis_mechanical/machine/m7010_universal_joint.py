"""mechanical/M-7010 — single universal joint: speed variation and torques."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._coupling import UNIVERSAL_JOINT, angle, inertia, largest_acceleration, omega
from ._drive import positive

CALC_ID = "mechanical/M-7010"


def _formula(v, ctx):
    bend, phi, turn = math.radians(v["joint_angle"]), math.radians(v["rotation_angle"]), omega(v["speed"])
    c, square = math.cos(bend), math.sin(bend) ** 2
    below = 1.0 - square * math.cos(phi) ** 2
    ahead = math.atan2(math.sin(phi) * math.cos(phi) * (1.0 - c), c * math.cos(phi) ** 2 + math.sin(phi) ** 2)
    peak, at = largest_acceleration(c)
    out = {
        "speed_ratio": c / below,
        "output_speed": v["speed"] * c / below,
        "output_angle": math.degrees(phi + ahead),
        "angular_acceleration": -(turn**2) * c * square * math.sin(2.0 * phi) / below**2,
        "maximum_speed": v["speed"] / c,
        "minimum_speed": v["speed"] * c,
        "nonuniformity": math.tan(bend) * math.sin(bend),
        "angle_error": math.degrees(math.atan((1.0 - c) / (2.0 * math.sqrt(c)))),
        "maximum_acceleration": turn**2 * peak,
        "acceleration_angle": at,
    }
    if v["driven_inertia"] is not None:
        out["inertia_torque"] = v["driven_inertia"] * out["maximum_acceleration"]
    torque = v["torque"]
    if torque is not None:
        out |= {
            "maximum_output_torque": torque / c,
            "minimum_output_torque": torque * c,
            "input_bending_moment": torque * math.tan(bend),
            "output_bending_moment": torque * math.sin(bend),
        }
        if "inertia_torque" in out and out["inertia_torque"] > torque:
            ctx.warn(
                "inertia_torque_large",
                "The torque from the uneven speed is larger than the torque of the drive. Use a smaller angle, a lower speed "
                "or two joints, see mechanical/M-7011.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Universal joint: speed variation, acceleration and torque",
        version="1.0.0",
        summary="Uneven speed of the shaft behind a single universal joint, its angular acceleration, the swing of the torque and "
        "the bending moments on both shafts.",
        keywords=(
            "universal joint",
            "cardan joint",
            "Hooke joint",
            "U-joint speed variation",
            "joint angle",
            "万向节",
            "十字轴万向节",
            "万向联轴器",
            "转速波动",
        ),
        inputs=(
            angle("joint_angle", "Angle between the two shafts.", "β"),
            positive("speed", "Constant speed of the driving shaft.", "rpm", "n"),
            Param(
                "rotation_angle",
                "Angle of the driving shaft. It is 0° where the driving fork lies in the plane of the two shafts.",
                unit="deg",
                symbol="φ",
                default=0.0,
                default_reason="position with the highest output speed",
                hard_min=0.0,
                hard_max=360.0,
            ),
            positive("torque", "Constant torque of the driving shaft.", "N*m", "T", required=False),
            inertia("driven_inertia", "Inertia that turns with the driven shaft.", "J", required=False),
        ),
        outputs=(
            Output("maximum_speed", "Highest speed of the driven shaft.", "rpm", "n_max"),
            Output("minimum_speed", "Lowest speed of the driven shaft.", "rpm", "n_min"),
            Output("nonuniformity", "Speed range over the driving speed.", "1", "U"),
            Output("angle_error", "Largest lead or lag of the driven shaft.", "deg", "Δ_φ"),
            Output("maximum_acceleration", "Largest angular acceleration of the driven shaft.", "rad/s**2", "ε_max"),
            Output("acceleration_angle", "Angle of the driving shaft at which it occurs.", "deg", "φ_ε"),
            Output("speed_ratio", "Speed of the driven shaft over the driving speed at φ.", "1", "i"),
            Output("output_speed", "Speed of the driven shaft at φ.", "rpm", "n_2"),
            Output("output_angle", "Angle of the driven shaft at φ, from its position at φ = 0.", "deg", "φ_2"),
            Output("angular_acceleration", "Angular acceleration of the driven shaft at φ.", "rad/s**2", "ε_2"),
            Output("maximum_output_torque", "Largest torque in the driven shaft.", "N*m", "T_max"),
            Output("minimum_output_torque", "Smallest torque in the driven shaft.", "N*m", "T_min"),
            Output("input_bending_moment", "Largest bending moment on the driving shaft.", "N*m", "M_1"),
            Output("output_bending_moment", "Largest bending moment on the driven shaft.", "N*m", "M_2"),
            Output("inertia_torque", "Torque to speed the driven inertia up and down.", "N*m", "T_J"),
        ),
        formulas=(
            "tan φ_2 = tan φ/cos β, i = cos β/(1 − sin² β·cos² φ), n_2 = i·n",
            "ε_2 = −ω²·cos β·sin² β·sin 2φ/(1 − sin² β·cos² φ)², ω = π·n/30",
            "n_max = n/cos β, n_min = n·cos β, U = tan β·sin β",
            "tan Δ_φ = (1 − cos β)/(2·√cos β)",
            "ε_max = |ε_2(φ_ε)|, cos 2φ_ε = √(q² + 2) − q, q = (2 − sin² β)/(2·sin² β)",
            "T_max = T/cos β, T_min = T·cos β, M_1 = T·tan β, M_2 = T·sin β, T_J = J·ε_max",
        ),
        assumptions=(
            "The driving shaft turns evenly and the shafts are stiff.",
            "Torques are without friction and without the inertia of the driven side.",
        ),
        limitations=("The angle that a joint allows and the life of its needle bearings come from the maker.",),
        sources=(UNIVERSAL_JOINT,),
        related=("mechanical/M-7011", "mechanical/M-7001", "mechanical/M-2109"),
        formula=_formula,
    )
)
