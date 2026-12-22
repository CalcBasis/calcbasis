"""mechanical/M-7103 — cone clutch or cone brake."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._brake import ALLOWABLE, FRICTION, PRESSURE_LAWS, STATE, mean_radius, peak_pressure, pressure_check, ring
from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7103"

CONE = Source(
    title="Forces on a friction cone",
    license_status="own_derivation",
    note="With the normal force N on the cone the axial force is N·sin α while the faces rub around, N·(sin α + μ·cos α) "
    "while the cone is still being pushed in, and N·(μ·cos α − sin α) is needed to pull it out.",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "axial_force", "required_torque")
    outer, inner = ring(CALC_ID, v)
    friction, state = v["friction_coefficient"], v["lining_state"]
    slope = math.radians(v["cone_angle"])
    arm = mean_radius(state, outer, inner)
    if given == "axial_force":
        force = v["axial_force"]
        torque = friction * force * arm / math.sin(slope)
    else:
        torque = v["required_torque"] * 1000.0 * v["service_factor"]
        force = torque * math.sin(slope) / (friction * arm)
    normal = force / math.sin(slope)
    peak = peak_pressure(state, force, outer, inner)
    pull = normal * (friction * math.cos(slope) - math.sin(slope))
    result = {
        "friction_torque": torque / 1000.0,
        "clamp_force": force,
        "engagement_force": normal * (math.sin(slope) + friction * math.cos(slope)),
        "release_force": max(pull, 0.0),
        "normal_force": normal,
        "largest_pressure": peak,
        "effective_radius": arm,
        "face_width": (outer - inner) / math.sin(slope),
        "sticking_angle": math.degrees(math.atan(friction)),
    }
    if given == "axial_force":
        result["usable_torque"] = torque / 1000.0 / v["service_factor"]
    if pull > 1e-9 * normal:
        ctx.warn(
            "cone_sticks",
            f"The cone angle of {v['cone_angle']:g}° is below the friction angle of {result['sticking_angle']:.3g}°. The cone "
            f"stays stuck and needs {pull:.4g} N to come out.",
        )
    pressure_check(ctx, peak, v["allowable_pressure"], result)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cone clutch and cone brake",
        version="1.0.0",
        summary=(
            "Torque, axial force, engagement and release force and lining pressure of a cone clutch or a cone brake, and whether "
            "the cone sticks."
        ),
        keywords=(
            "cone clutch",
            "cone brake",
            "synchronizer ring",
            "conical clutch",
            "圆锥离合器",
            "锥形制动器",
            "圆锥制动器",
            "同步器锥面",
        ),
        inputs=(
            positive("outer_diameter", "Diameter of the cone at its large end.", "mm", "D_o"),
            positive("inner_diameter", "Diameter of the cone at its small end.", "mm", "D_i"),
            Param(
                "cone_angle",
                "Angle between the cone and its axis, half of the full cone angle.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            FRICTION,
            positive(
                "axial_force",
                "Axial force while the cone slips. Give this or required_torque.",
                "N",
                "F",
                required=False,
            ),
            positive("required_torque", "Torque that the clutch has to carry.", "N*m", "T", required=False),
            positive(
                "service_factor",
                "Reserve between the friction torque and the torque in use.",
                None,
                "K",
                required=False,
                default=1.0,
                default_reason="no reserve; 1.2 to 2 is common",
            ),
            STATE,
            ALLOWABLE,
        ),
        outputs=(
            Output("friction_torque", "Torque at which the cone slips.", "N*m", "T_f"),
            Output("usable_torque", "Friction torque divided by the service factor.", "N*m", "T"),
            Output("clamp_force", "Axial force while the cone slips.", "N", "F"),
            Output(
                "engagement_force", "Axial force to seat the cone at rest, against friction along the cone.", "N", "F_e"
            ),
            Output("release_force", "Pull that frees the cone; zero if it comes loose by itself.", "N", "F_r"),
            Output("normal_force", "Force square to the cone.", "N", "N"),
            Output("largest_pressure", "Largest pressure on the lining.", "MPa", "p_max"),
            Output("pressure_utilization", "Largest pressure over the allowable one.", "percent", "U"),
            Output("effective_radius", "Radius at which the friction force acts.", "mm", "r_m"),
            Output("face_width", "Width of the lining along the cone.", "mm", "b"),
            Output("sticking_angle", "Cone angle below which the cone sticks.", "deg", "ρ"),
        ),
        formulas=(
            "T_f = μ·F·r_m/sin α, T_f = K·T, N = F/sin α",
            "F_e = N·(sin α + μ·cos α), F_r = N·(μ·cos α − sin α) ≥ 0, tan ρ = μ",
            "worn in: r_m = (D_o + D_i)/4, p_max = 2·F/(π·D_i·(D_o − D_i))",
            "new: r_m = (D_o³ − D_i³)/(3·(D_o² − D_i²)), p_max = 4·F/(π·(D_o² − D_i²))",
            "b = (D_o − D_i)/(2·sin α)",
        ),
        assumptions=("Stiff cones that touch over the whole width and the same friction coefficient everywhere.",),
        limitations=(
            "Small errors of the cone angle move the contact to one edge and raise the pressure.",
            "The friction at rest is often higher than while sliding; use the higher value to judge sticking.",
        ),
        sources=(PRESSURE_LAWS, CONE),
        related=("mechanical/M-7101", "mechanical/M-7104"),
        formula=_formula,
    )
)
