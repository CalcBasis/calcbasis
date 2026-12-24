"""mechanical/C-8103 — Sliding and rocking vibration of a block foundation under a machine (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, not_negative, positive, zero
from ._machine import REDUCTION, RIGID, SCOPE, SPEED, amplification, angular, damping, warn_resonance

CALC_ID = "mechanical/C-8103"


def _formula(v, ctx):
    omega = angular(v["speed"])
    m, inertia, h1, h2 = v["mass"], v["inertia"], v["top_height"], v["base_height"]
    slide = v["horizontal_stiffness"] / m
    rock = (v["rocking_stiffness"] + v["horizontal_stiffness"] * h2**2) / inertia
    root = math.sqrt((slide - rock) ** 2 + 4.0 * m * h2**2 / inertia * slide**2)
    high = (slide + rock + root) / 2.0
    # The product of the two roots is exact, their difference is not.
    low = slide * v["rocking_stiffness"] / inertia / high
    arm1 = slide * h2 / (slide - low)
    arm2 = slide * h2 / (high - slide)
    force = v["horizontal_force"]
    level = h1 + v["force_height"]
    extra = v["vertical_force"] * v["force_eccentricity"] + v["moment"]
    if force == 0.0 and extra == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing moves the block.",
            hint="Give horizontal_force, moment, or vertical_force with force_eccentricity.",
        )
    if level < -h2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the horizontal force acts below the base.",
            hint="force_height counts from the top of the block upwards.",
        )
    angles = []
    for square, arm, zeta, sign, name in (
        (low, arm1, v["damping_1"], 1.0, "resonance_1"),
        (high, arm2, v["damping_2"], -1.0, "resonance_2"),
    ):
        natural = math.sqrt(square)
        moment = force * (level + sign * arm) + extra
        angles.append(moment / ((inertia + m * arm**2) * square) * amplification(omega, natural, zeta, CALC_ID))
        warn_resonance(omega / natural, ctx, name)
    ground = v["stiffness_source"] == "calculated_ground"
    first, second = angles
    across = abs(first * (arm1 + h1) + second * (h1 - arm2)) * (0.85 if ground else 1.0)
    up = abs(first + second) * v["point_distance"] * (0.7 if ground else 1.0)
    return {
        "horizontal_displacement": across * 1e6,
        "vertical_displacement": up * 1e6,
        "first_frequency": math.sqrt(low) / (2.0 * math.pi),
        "second_frequency": math.sqrt(high) / (2.0 * math.pi),
        "first_arm": arm1,
        "second_arm": arm2,
        "first_rotation": first,
        "second_rotation": second,
        "sliding_frequency": math.sqrt(slide) / (2.0 * math.pi),
        "rocking_frequency": math.sqrt(rock) / (2.0 * math.pi),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sliding and rocking vibration of a block foundation under a machine (GB 50040)",
        version="1.0.0",
        summary="The two natural frequencies of sliding coupled with rocking of a block foundation, and the displacement at a point on top under a horizontal force, an eccentric vertical force and a moment, to GB 50040-2020, 5.2.3 and 5.2.4.",
        keywords=(
            "machine block sway",
            "sideways push",
            "compressor pushes sideways",
            "机器基础晃动",
            "block foundation",
            "coupled vibration",
            "sliding and rocking",
            "machine foundation",
            "natural frequency",
            "mode shape",
            "大块式基础",
            "水平回转耦合振动",
            "耦合振动",
            "回转振动",
            "水平扰力",
            "固有频率",
            "振型",
            "动力机器基础",
            "GB 50040",
        ),
        inputs=(
            zero(
                "horizontal_force",
                "Amplitude of the horizontal force.",
                "kN",
                "F_vx",
                "only a moment or an eccentric vertical force acts",
            ),
            Param(
                "force_height",
                "Height of this force above the top of the block. Negative below the top.",
                unit="m",
                symbol="h_0",
                default=0.0,
                default_reason="the force acts at the top of the block",
            ),
            zero(
                "vertical_force",
                "Amplitude of a vertical force that passes beside the centre of gravity.",
                "kN",
                "F_vz",
                "no eccentric vertical force",
            ),
            zero(
                "force_eccentricity",
                "Horizontal distance of the vertical force from the centre of gravity.",
                "m",
                "e_x",
                "the vertical force is centred",
            ),
            zero(
                "moment",
                "Amplitude of the rocking moment of the machine.",
                "kN*m",
                "M_θ",
                "the machine gives no moment of its own",
            ),
            SPEED,
            positive("mass", "Mass of the block with machine and soil (C-8007).", "t", "m"),
            positive(
                "inertia",
                "Mass moment of inertia about the horizontal axis of rocking through the centre of gravity (C-8007).",
                "t*m**2",
                "J_φ",
            ),
            positive("horizontal_stiffness", "Stiffness against sliding (C-8002 or C-8004).", "kN/m", "K_x"),
            positive(
                "rocking_stiffness",
                "Stiffness against rocking about the same axis (C-8002 or C-8004).",
                "kN*m/rad",
                "K_φ",
            ),
            not_negative("top_height", "Height of the point on top above the centre of gravity.", "m", "h_1"),
            positive("base_height", "Height of the centre of gravity above the bottom of the base.", "m", "h_2"),
            not_negative(
                "point_distance",
                "Horizontal distance of the point on top from the centre of gravity, in the direction of sliding.",
                "m",
                "l_x",
            ),
            damping("damping_1", "Damping ratio of the first mode (C-8003).", "ζ_h1"),
            damping("damping_2", "Damping ratio of the second mode (C-8003).", "ζ_h2"),
            REDUCTION,
        ),
        outputs=(
            Output("horizontal_displacement", "Horizontal displacement of the point.", "um", "u_xφ"),
            Output("vertical_displacement", "Vertical displacement of the point from rocking.", "um", "u_zφ"),
            Output("first_frequency", "First natural frequency.", "Hz", "f_n1"),
            Output("second_frequency", "Second natural frequency.", "Hz", "f_n2"),
            Output(
                "first_arm",
                "Depth of the centre of rotation of the first mode below the centre of gravity.",
                "m",
                "ρ_1",
            ),
            Output(
                "second_arm",
                "Height of the centre of rotation of the second mode above the centre of gravity.",
                "m",
                "ρ_2",
            ),
            Output("first_rotation", "Angle of the first mode.", "rad", "u_φ1"),
            Output("second_rotation", "Angle of the second mode.", "rad", "u_φ2"),
            Output("sliding_frequency", "Frequency of sliding alone.", "Hz", "f_nx"),
            Output("rocking_frequency", "Frequency of rocking alone.", "Hz", "f_nφ"),
        ),
        formulas=(
            "ω_nx² = K_x/m, ω_nφ² = (K_φ + K_x·h_2²)/J_φ, f = ω/(2·π)",
            "ω_n1², ω_n2² = ½·((ω_nx² + ω_nφ²) ∓ √((ω_nx² − ω_nφ²)² + 4·m·h_2²·ω_nx⁴/J_φ))",
            "ρ_1 = ω_nx²·h_2/(ω_nx² − ω_n1²), ρ_2 = ω_nx²·h_2/(ω_n2² − ω_nx²)",
            "M_1 = F_vx·(h_1 + h_0 + ρ_1) + F_vz·e_x + M_θ",
            "M_2 = F_vx·(h_1 + h_0 − ρ_2) + F_vz·e_x + M_θ",
            "D_i = 1/√((1 − ω²/ω_ni²)² + 4·ζ_hi²·ω²/ω_ni²), ω = 2·π·n/60",
            "u_φi = M_i/((J_φ + m·ρ_i²)·ω_ni²)·D_i",
            "u_xφ = |u_φ1·(ρ_1 + h_1) + u_φ2·(h_1 − ρ_2)|, times 0.85 for calculated_ground",
            "u_zφ = |u_φ1 + u_φ2|·l_x, times 0.7 for calculated_ground",
        ),
        assumptions=(
            RIGID,
            "The standard adds the two modes without their phase. Here the forces share one phase and one frequency.",
            "The formulas hold for both directions. For rocking about the x axis use the stiffness and the inertia of that axis (5.2.4).",
        ),
        limitations=(
            SCOPE,
            "Above the first natural frequency the modes move against each other and the sum of the standard is only an estimate.",
            "Add the vertical displacement from C-8101 at the same point, and the twisting from C-8102.",
            "For piles use the stiffness, the mass and the inertia with the piles (3.4.19).",
        ),
        sources=(
            gb50040(
                "5.2.3, 5.2.4, 3.4.11",
                "Coupled sliding and rocking in both directions, and the reduction for calculated ground.",
            ),
        ),
        related=(
            "mechanical/C-8002",
            "mechanical/C-8007",
            "mechanical/C-8101",
            "mechanical/C-8104",
        ),
        formula=_formula,
    )
)
