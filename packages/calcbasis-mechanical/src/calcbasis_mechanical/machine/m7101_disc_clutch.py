"""mechanical/M-7101 — disc clutch or disc brake with full ring faces."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._brake import ALLOWABLE, FRICTION, PRESSURE_LAWS, STATE, mean_radius, peak_pressure, pressure_check, ring
from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7101"


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "axial_force", "required_torque")
    outer, inner = ring(CALC_ID, v)
    faces, friction, state = v["friction_faces"], v["friction_coefficient"], v["lining_state"]
    ratio = inner / outer
    if not 0.4 <= ratio <= 0.9:
        ctx.warn(
            "ring_shape",
            f"The inner diameter is {ratio:.3g} times the outer one. Linings mostly have 0.6 to 0.8; a wide ring wears "
            "unevenly and a narrow one needs a lot of pressure.",
        )
    arm = mean_radius(state, outer, inner)
    if given == "axial_force":
        force = v["axial_force"]
        torque = faces * friction * force * arm
    else:
        torque = v["required_torque"] * 1000.0 * v["service_factor"]
        force = torque / (faces * friction * arm)
    peak = peak_pressure(state, force, outer, inner)
    area = math.pi * (outer**2 - inner**2)
    result = {
        "friction_torque": torque / 1000.0,
        "clamp_force": force,
        "effective_radius": arm,
        "largest_pressure": peak,
        "mean_pressure": force / area,
        "face_area": area,
    }
    if given == "axial_force":
        result["usable_torque"] = torque / 1000.0 / v["service_factor"]
    if v["speed"] is not None:
        result["rim_speed"] = v["speed"] * math.pi / 30.0 * outer / 1000.0
    pressure_check(ctx, peak, v["allowable_pressure"], result)
    if v["allowable_pressure"] is not None:
        result["torque_at_allowable"] = torque / 1000.0 * v["allowable_pressure"] / peak
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Disc clutch torque and force",
        version="1.0.0",
        summary=(
            "Friction torque, axial force and lining pressure of a clutch or brake with flat ring faces, for new and for worn-in "
            "linings."
        ),
        keywords=(
            "disc clutch",
            "plate clutch",
            "friction clutch",
            "uniform wear",
            "uniform pressure",
            "clutch torque",
            "盘式离合器",
            "摩擦离合器",
            "单片离合器",
            "离合器扭矩",
        ),
        inputs=(
            positive("outer_diameter", "Outer diameter of the lining.", "mm", "D_o"),
            positive("inner_diameter", "Inner diameter of the lining.", "mm", "D_i"),
            Param(
                "friction_faces",
                "Number of friction faces. A single disc gripped on both sides has 2.",
                symbol="z",
                default=2,
                default_reason="single disc, gripped on both sides",
                hard_min=1,
                hard_max=100,
                whole=True,
            ),
            FRICTION,
            positive(
                "axial_force", "Force that presses the faces together. Give this or required_torque.", "N", "F", False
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
            positive("speed", "Speed difference when it slips, for the rim speed.", "rpm", "n", required=False),
        ),
        outputs=(
            Output("friction_torque", "Torque at which the clutch slips.", "N*m", "T_f"),
            Output("usable_torque", "Friction torque divided by the service factor.", "N*m", "T"),
            Output("clamp_force", "Axial force.", "N", "F"),
            Output(
                "largest_pressure", "Largest pressure on the lining; at the inner edge once worn in.", "MPa", "p_max"
            ),
            Output("mean_pressure", "Force over the area of one face.", "MPa", "p_m"),
            Output("pressure_utilization", "Largest pressure over the allowable one.", "percent", "U"),
            Output(
                "torque_at_allowable", "Friction torque when the lining reaches its allowable pressure.", "N*m", "T_zul"
            ),
            Output("effective_radius", "Radius at which the friction force acts.", "mm", "r_m"),
            Output("face_area", "Area of one friction face.", "mm**2", "A"),
            Output("rim_speed", "Sliding speed at the outer edge.", "m/s", "v_o"),
        ),
        formulas=(
            "T_f = z·μ·F·r_m, T_f = K·T",
            "worn in: r_m = (D_o + D_i)/4, p_max = 2·F/(π·D_i·(D_o − D_i))",
            "new: r_m = (D_o³ − D_i³)/(3·(D_o² − D_i²)), p_max = 4·F/(π·(D_o² − D_i²))",
            "A = π·(D_o² − D_i²)/4, p_m = F/A, T_zul = T_f·p_zul/p_max",
        ),
        assumptions=(
            "Flat stiff discs, the same friction coefficient everywhere, and every face carries the full axial force.",
        ),
        limitations=(
            "With many discs the splines hold back part of the force; use mechanical/M-7102.",
            "Grooves in the lining reduce the area and raise the pressure.",
            "Heat often decides the size; check it with mechanical/M-7104 and mechanical/M-7207.",
        ),
        sources=(PRESSURE_LAWS,),
        related=("mechanical/M-7102", "mechanical/M-7104", "mechanical/M-7204"),
        formula=_formula,
    )
)
