"""mechanical/C-8102 — Twisting vibration of a block foundation under a machine (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import gb50040, not_negative, positive, zero
from ._machine import REDUCTION, RIGID, SCOPE, SPEED, amplification, angular, damping, warn_resonance

CALC_ID = "mechanical/C-8102"


def _formula(v, ctx):
    omega = angular(v["speed"])
    moment = v["moment"] + v["horizontal_force"] * v["force_eccentricity"]
    if moment <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is no twisting moment.",
            hint="Give moment, or horizontal_force with force_eccentricity.",
        )
    natural = math.sqrt(v["stiffness"] / v["inertia"])
    factor = amplification(omega, natural, v["damping"], CALC_ID)
    angle = moment / v["stiffness"] * factor * (0.85 if v["stiffness_source"] == "calculated_ground" else 1.0)
    warn_resonance(omega / natural, ctx)
    along_x, along_y = angle * v["point_y"], angle * v["point_x"]
    return {
        "displacement_x": along_x * 1e6,
        "displacement_y": along_y * 1e6,
        "total_displacement": math.hypot(along_x, along_y) * 1e6,
        "rotation": angle,
        "natural_frequency": natural / (2.0 * math.pi),
        "frequency_ratio": omega / natural,
        "dynamic_factor": factor,
        "total_moment": moment,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Twisting vibration of a block foundation under a machine (GB 50040)",
        version="1.0.0",
        summary="Vibration of a block foundation about its vertical axis under a twisting moment and an eccentric horizontal force, and the displacement at a point on top, to GB 50040-2020, 5.2.2.",
        keywords=(
            "block foundation",
            "torsional vibration",
            "yaw",
            "machine foundation",
            "natural frequency",
            "大块式基础",
            "扭转振动",
            "扭转力矩",
            "水平扰力",
            "动力机器基础",
            "强迫振动",
            "固有频率",
            "GB 50040",
        ),
        inputs=(
            zero(
                "moment",
                "Amplitude of the twisting moment of the machine.",
                "kN*m",
                "M_ψ",
                "only an eccentric horizontal force acts",
            ),
            zero(
                "horizontal_force",
                "Amplitude of the horizontal force of the machine along x.",
                "kN",
                "F_vx",
                "only a moment acts",
            ),
            zero(
                "force_eccentricity",
                "Distance of this force from the vertical axis through the centre of gravity.",
                "m",
                "e_y",
                "the force passes through the axis",
            ),
            SPEED,
            positive("stiffness", "Stiffness against twisting (C-8002 or C-8004).", "kN*m/rad", "K_ψ"),
            damping("damping", "Damping ratio of the twisting vibration (C-8003).", "ζ_ψ"),
            positive("inertia", "Mass moment of inertia about the vertical axis (C-8007).", "t*m**2", "J_ψ"),
            not_negative("point_x", "Distance of the point on top from the vertical axis, along x.", "m", "l_x"),
            not_negative("point_y", "The same distance along y.", "m", "l_y"),
            REDUCTION,
        ),
        outputs=(
            Output("displacement_x", "Displacement of the point along x.", "um", "u_xψ"),
            Output("displacement_y", "Displacement of the point along y.", "um", "u_yψ"),
            Output("total_displacement", "Both together.", "um", "u_h"),
            Output("rotation", "Amplitude of the angle.", "rad", "u_ψ"),
            Output("natural_frequency", "Natural frequency of the twisting vibration.", "Hz", "f_nψ"),
            Output("frequency_ratio", "Frequency of the force over the natural frequency.", "1", "r"),
            Output("dynamic_factor", "Angle over that of the same moment at rest.", "1", "D"),
            Output("total_moment", "Moment about the axis.", "kN*m", "M_t"),
        ),
        formulas=(
            "M_t = M_ψ + F_vx·e_y",
            "ω_nψ = √(K_ψ/J_ψ), f_nψ = ω_nψ/(2·π), ω = 2·π·n/60, r = ω/ω_nψ",
            "D = 1/√((1 − r²)² + 4·ζ_ψ²·r²)",
            "u_ψ = k·M_t/K_ψ·D, k = 0.85 for calculated_ground (3.4.11), else 1.0",
            "u_xψ = u_ψ·l_y, u_yψ = u_ψ·l_x, u_h = √(u_xψ² + u_yψ²)",
        ),
        assumptions=(
            RIGID,
            "Moment and force act together, in the same phase.",
        ),
        limitations=(
            SCOPE,
            "The horizontal force also moves and rocks the block (C-8103). Add the displacements with C-8104.",
        ),
        sources=(gb50040("5.2.2, 3.4.11", "Twisting vibration of the block and the reduction for calculated ground."),),
        related=(
            "mechanical/C-8002",
            "mechanical/C-8007",
            "mechanical/C-8103",
            "mechanical/C-8104",
        ),
        formula=_formula,
    )
)
