"""mechanical/M-8104 — slider crank: motion of the slider and forces."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._linkage import OFFSET, RADIUS, ROD, SLIDER_ANGLE, SLIDER_CRANK, dead_centres, slider
from ._motion import RPM

CALC_ID = "mechanical/M-8104"


def _formula(v, ctx):
    r, rod, offset, phi = v["crank_radius"], v["rod_length"], v["offset"], math.radians(v["crank_angle"])
    outer, inner = dead_centres(CALC_ID, r, rod, offset)
    x, dx, ddx, beta = slider(r, rod, offset, phi)
    result = {
        "stroke": outer - inner,
        "displacement": outer - x,
        "rod_angle": math.degrees(beta),
        "lever_arm": abs(dx),
    }
    if v["speed"] is not None:
        omega = v["speed"] * RPM
        result["velocity"] = dx * omega / 1000.0
        result["acceleration"] = ddx * omega**2 / 1000.0
        result["mean_speed"] = 2.0 * (outer - inner) * v["speed"] / 60000.0
    force, torque = v["slider_force"], v["crank_torque"]
    if force is not None and torque is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: slider_force and crank_torque are both given.",
            hint="Give only one of them; the other one is calculated.",
        )
    if torque is not None:
        if abs(dx) < 1e-9 * r:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: at a dead centre any slider force is possible for a given torque.",
                hint="Choose another crank angle or give slider_force.",
            )
        force = 1000.0 * torque / abs(dx)
        result["slider_force_from_torque"] = force
    if force is not None:
        result["rod_force"] = force / math.cos(beta)
        result["side_force"] = force * abs(math.tan(beta))
        if torque is None:
            result["torque_from_force"] = force * abs(dx) / 1000.0
    largest = math.degrees(math.asin((r + abs(offset)) / rod))
    if largest > 30.0:
        ctx.warn("steep_rod", f"The rod leans up to {largest:.3g}°. Side force and wear of the guide become large.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Slider crank: motion and forces",
        version="1.0.0",
        summary=(
            "Stroke, position, speed and acceleration of the slider, rod angle, rod force, side force and torque, also with an offset."
        ),
        keywords=(
            "slider crank",
            "crank mechanism",
            "connecting rod force",
            "piston speed",
            "曲柄滑块",
            "偏置曲柄滑块",
            "连杆力",
            "活塞速度",
        ),
        inputs=(
            RADIUS,
            ROD,
            OFFSET,
            SLIDER_ANGLE,
            Param("speed", "Speed of the crank.", unit="rpm", symbol="n", required=False, hard_min=0.0),
            Param(
                "slider_force",
                "Force along the slider line, as the crank feels it at this position.",
                unit="N",
                symbol="F",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "crank_torque",
                "Torque at the crank, in place of the force.",
                unit="N*m",
                symbol="T",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("stroke", "Stroke of the slider.", "mm", "H"),
            Output("displacement", "Distance from the outer dead centre.", "mm", "s"),
            Output("velocity", "Speed of the slider, positive away from the crank.", "m/s", "v"),
            Output("acceleration", "Acceleration of the slider, positive away from the crank.", "m/s**2", "a"),
            Output("mean_speed", "Mean speed of the slider.", "m/s", "v_m"),
            Output("rod_angle", "Angle between rod and slider line.", "deg", "β"),
            Output(
                "lever_arm", "Slider travel per angle of the crank, which is the lever arm of the force.", "mm", "h_T"
            ),
            Output("rod_force", "Force along the rod.", "N", "F_S"),
            Output("side_force", "Force of the slider on its guide.", "N", "F_N"),
            Output("torque_from_force", "Torque at the crank for the given force.", "N*m", "T_F"),
            Output("slider_force_from_torque", "Force at the slider for the given torque.", "N", "F_T"),
        ),
        formulas=(
            "sin β = (r·sin φ − e)/l, x = r·cos φ + l·cos β",
            "H = √((l + r)² − e²) − √((l − r)² − e²), s = √((l + r)² − e²) − x",
            "x' = −r·sin(φ + β)/cos β, h_T = |x'|",
            "x'' = −r·cos(φ + β)/cos β − r²·cos² φ/(l·cos³ β)",
            "v = x'·ω, a = x''·ω², ω = π·n/30, v_m = 2·H·n/60",
            "F_S = F/cos β, F_N = F·|tan β|, T_F = F·h_T, F_T = T/h_T",
        ),
        assumptions=("Rigid parts, no friction, and the crank turns at constant speed.",),
        limitations=("The forces do not contain the inertia of the parts; see M-8105.",),
        sources=(SLIDER_CRANK,),
        related=("mechanical/M-8105", "mechanical/M-8106", "mechanical/M-8109"),
        formula=_formula,
    )
)
