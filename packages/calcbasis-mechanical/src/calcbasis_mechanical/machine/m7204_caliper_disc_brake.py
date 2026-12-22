"""mechanical/M-7204 — caliper disc brake with ring segment pads."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._brake import ALLOWABLE, FRICTION, PRESSURE_LAWS, STATE, mean_radius, peak_pressure, pressure_check, ring
from ._drive import exactly_one, positive

CALC_ID = "mechanical/M-7204"


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "pad_force", "line_pressure", "required_torque")
    outer, inner = ring(CALC_ID, v)
    faces, friction, state = v["friction_faces"], v["friction_coefficient"], v["lining_state"]
    angle = math.radians(v["pad_angle"])
    arm = mean_radius(state, outer, inner)
    piston = v["piston_diameter"]
    piston_area = None if piston is None else v["pistons_per_pad"] * math.pi * piston**2 / 4.0
    if given == "pad_force":
        force = v["pad_force"]
    elif given == "line_pressure":
        exactly_one(CALC_ID, v, "piston_diameter")
        force = v["line_pressure"] * piston_area
    else:
        force = v["required_torque"] * 1000.0 / (faces * friction * arm)
    torque = faces * friction * force * arm
    share = angle / (2.0 * math.pi)
    peak = peak_pressure(state, force, outer, inner, share)
    area = share * math.pi * (outer**2 - inner**2)
    result = {
        "brake_torque": torque / 1000.0,
        "force_on_pad": force,
        "largest_pressure": peak,
        "mean_pressure": force / area,
        "effective_radius": arm,
        "force_radius": arm * math.sin(angle / 2.0) / (angle / 2.0),
        "pad_area": area,
        "friction_force": friction * force,
    }
    if piston_area is not None:
        result["hydraulic_pressure"] = force / piston_area
    if v["wheel_diameter"] is not None:
        result["wheel_force"] = 2.0 * torque / v["wheel_diameter"]
    if v["pad_angle"] > 120.0:
        ctx.warn("wide_pad", "The pad covers more than 120° of the disc. The disc can hardly cool.")
    pressure_check(ctx, peak, v["allowable_pressure"], result)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Caliper disc brake",
        version="1.0.0",
        summary=(
            "Brake torque, pad force, hydraulic pressure and pad pressure of a disc brake with a caliper and pads shaped like a "
            "piece of a ring."
        ),
        keywords=(
            "disc brake",
            "caliper brake",
            "brake pad",
            "brake line pressure",
            "钳盘式制动器",
            "盘式制动器",
            "刹车片",
            "制动钳",
        ),
        inputs=(
            positive("outer_diameter", "Diameter of the disc at the outer edge of the pad.", "mm", "D_o"),
            positive("inner_diameter", "Diameter of the disc at the inner edge of the pad.", "mm", "D_i"),
            Param(
                "pad_angle",
                "Angle of the disc that one pad covers.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=360.0,
            ),
            Param(
                "friction_faces",
                "Number of pads that press on the disc. One caliper has 2.",
                symbol="z",
                default=2,
                default_reason="one caliper with a pad on each side",
                hard_min=1,
                hard_max=100,
                whole=True,
            ),
            FRICTION,
            positive(
                "pad_force",
                "Force on each pad. Give this, line_pressure or required_torque.",
                "N",
                "F",
                required=False,
            ),
            positive(
                "line_pressure", "Pressure in the cylinders; needs piston_diameter.", "MPa", "p_h", required=False
            ),
            positive("required_torque", "Brake torque that is needed.", "N*m", "T", required=False),
            positive("piston_diameter", "Diameter of a piston.", "mm", "d_p", required=False),
            Param(
                "pistons_per_pad",
                "Pistons that press on one pad. In a floating caliper the housing passes the same force to the other pad.",
                symbol="k",
                default=1,
                default_reason="one piston",
                hard_min=1,
                hard_max=20,
                whole=True,
            ),
            STATE,
            ALLOWABLE,
            positive(
                "wheel_diameter", "Diameter of a wheel on the same shaft, for the force at its rim.", "mm", "D_w", False
            ),
        ),
        outputs=(
            Output("brake_torque", "Brake torque of all pads.", "N*m", "T"),
            Output("force_on_pad", "Force on each pad.", "N", "F"),
            Output("hydraulic_pressure", "Pressure in the cylinders.", "MPa", "p_h"),
            Output("largest_pressure", "Largest pressure on a pad.", "MPa", "p_max"),
            Output("pressure_utilization", "Largest pressure over the allowable one.", "percent", "U"),
            Output("mean_pressure", "Force over the area of the pad.", "MPa", "p_m"),
            Output("effective_radius", "Radius at which the friction force acts.", "mm", "r_m"),
            Output("force_radius", "Distance from the axis at which the piston should press.", "mm", "r_F"),
            Output("pad_area", "Area of one pad.", "mm**2", "A"),
            Output("friction_force", "Friction force on one pad, held by the caliper.", "N", "F_f"),
            Output("wheel_force", "Brake force at the rim of the wheel.", "N", "F_w"),
        ),
        formulas=(
            "T = z·μ·F·r_m, F = p_h·k·π·d_p²/4, F_f = μ·F, F_w = 2·T/D_w",
            "worn in: r_m = (D_o + D_i)/4, p_max = 4·F/(θ·D_i·(D_o − D_i))",
            "new: r_m = (D_o³ − D_i³)/(3·(D_o² − D_i²)), p_max = F/A",
            "A = θ·(D_o² − D_i²)/8, p_m = F/A",
            "r_F = r_m·sin(θ/2)/(θ/2)",
        ),
        assumptions=(
            "Pads shaped like a piece of a ring, pressed on at r_F, and the same friction coefficient everywhere.",
        ),
        limitations=(
            "For round pads use the ring segment with the same area and mean radius as an estimate.",
            "Losses in the seals and the force of the return springs are not included.",
            "Heat often decides the size of the disc; check it with mechanical/M-7207.",
        ),
        sources=(PRESSURE_LAWS,),
        related=("mechanical/M-7101", "mechanical/M-7206", "mechanical/M-7207"),
        formula=_formula,
    )
)
