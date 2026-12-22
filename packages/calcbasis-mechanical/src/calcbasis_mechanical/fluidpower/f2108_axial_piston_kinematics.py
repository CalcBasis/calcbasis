"""mechanical/F-2108 — motion of the pistons of a swash plate machine."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import positive

CALC_ID = "mechanical/F-2108"

SWASH = Source(
    title="CalcBasis derivation: piston on an inclined plate",
    license_status="own_derivation",
    note="Stroke, speed and acceleration by differentiating the position of the slipper on the plate; forces from the "
    "balance at the slipper without friction.",
)


def _formula(v, ctx):
    radius = v["pitch_circle_diameter"] / 2000.0  # m
    slope = math.tan(math.radians(v["swash_angle"]))
    omega = 2.0 * math.pi * v["speed"] / 60.0
    phi = math.radians(v["rotation_angle"])
    area = math.pi * v["piston_diameter"] ** 2 / 4e6  # m²
    out = {
        "stroke": 2000.0 * radius * slope,
        "position": 1000.0 * radius * slope * (1.0 - math.cos(phi)),
        "piston_speed": radius * omega * slope * math.sin(phi),
        "piston_acceleration": radius * omega**2 * slope * math.cos(phi),
        "largest_speed": radius * omega * slope,
        "largest_acceleration": radius * omega**2 * slope,
        "slipper_speed": radius * omega * math.sqrt(math.sin(phi) ** 2 * (1.0 + slope**2) + math.cos(phi) ** 2),
        "piston_flow": 6e4 * area * radius * omega * slope * math.sin(phi),
    }
    if v["pressure"] is not None:
        force = v["pressure"] * 1e5 * area
        out["piston_force"] = force
        out["side_force"] = force * slope
        out["slipper_force"] = force * math.sqrt(1.0 + slope**2)
    if v["piston_mass"] is not None:
        out["holding_force"] = v["piston_mass"] * radius * omega**2 * slope
        out["holding_pressure"] = out["holding_force"] / area / 1e5
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial piston machine: stroke, speed, acceleration and side force of a piston",
        version="1.0.0",
        summary=(
            "Motion of a piston in a swash plate pump or motor at any angle of rotation, with its share of the "
            "flow, the side force that presses it against its bore, and the force needed to keep the slipper on "
            "the plate."
        ),
        keywords=(
            "piston kinematics",
            "swash plate pump piston speed",
            "slipper lift",
            "piston side load swash plate",
            "instantaneous flow",
            "柱塞运动学",
            "柱塞速度 加速度",
            "滑靴",
            "斜盘泵柱塞侧向力",
            "瞬时流量",
        ),
        inputs=(
            positive("pitch_circle_diameter", "Diameter of the circle on which the pistons lie.", "mm", "D_p"),
            positive("piston_diameter", "Diameter of a piston.", "mm", "d"),
            Param(
                "swash_angle",
                "Angle of the swash plate.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=45.0,
                soft_max=25.0,
                range_reason="swash plate machines stay below about 20 degrees",
            ),
            positive("speed", "Speed of the shaft.", "rpm", "n"),
            Param(
                "rotation_angle",
                "Angle turned since the piston was at its outer dead centre.",
                unit="deg",
                symbol="φ",
                required=False,
                default=90.0,
                default_reason="mid-stroke, where the piston is fastest",
                hard_min=0.0,
                hard_max=360.0,
            ),
            pressure("pressure", "Pressure on the piston, to get the forces.", "p", required=False),
            positive("piston_mass", "Mass of a piston with its slipper.", "kg", "m", required=False),
        ),
        outputs=(
            Output("stroke", "Stroke of a piston.", "mm", "h"),
            Output("position", "Way of the piston from its outer dead centre.", "mm", "s"),
            Output("piston_speed", "Speed of the piston in its bore; negative while it moves out.", "m/s", "v"),
            Output("piston_acceleration", "Acceleration of the piston.", "m/s**2", "a"),
            Output("largest_speed", "Largest piston speed.", "m/s", "v_max"),
            Output("largest_acceleration", "Largest acceleration.", "m/s**2", "a_max"),
            Output("piston_flow", "Flow of this piston at that moment.", "L/min", "Q_K"),
            Output("slipper_speed", "Speed of the slipper on the plate.", "m/s", "v_G"),
            Output("piston_force", "Force of the pressure on the piston.", "N", "F_K"),
            Output("side_force", "Force across the piston, at the slipper.", "N", "F_Q"),
            Output("slipper_force", "Force of the slipper on the plate.", "N", "F_N"),
            Output("holding_force", "Force that keeps the slipper on the plate against the inertia.", "N", "F_H"),
            Output("holding_pressure", "Pressure behind the piston that gives this force.", "bar", "p_H"),
        ),
        formulas=(
            "ω = 2·π·n, R = D_p/2",
            "h = 2·R·tan α, s = R·tan α·(1 − cos φ)",
            "v = R·ω·tan α·sin φ, v_max = R·ω·tan α",
            "a = R·ω²·tan α·cos φ, a_max = R·ω²·tan α",
            "v_G = R·ω·√(sin²φ/cos²α + cos²φ)",
            "Q_K = π·d²/4·v",
            "F_K = p·π·d²/4, F_Q = F_K·tan α, F_N = F_K/cos α",
            "F_H = m·a_max, p_H = 4·F_H/(π·d²)",
        ),
        assumptions=(
            ("Cylinder block turns, the plate stands still, and the pistons are parallel to the shaft."),
            ("The slipper runs without friction."),
        ),
        limitations=(
            ("Friction in the bore and at the slipper, and the centrifugal force on the piston, come on top."),
            ("Bent axis machines move differently; for their stroke see mechanical/F-2105."),
        ),
        sources=(SWASH,),
        related=(
            "mechanical/F-2104",
            "mechanical/F-2011",
            "mechanical/F-2105",
            "mechanical/F-2008",
        ),
        formula=_formula,
    )
)
