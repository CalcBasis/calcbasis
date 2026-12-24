"""mechanical/C-8101 — Vertical vibration of a block foundation under a machine (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._gb import gb50040, positive, zero
from ._machine import REDUCTION, RIGID, SCOPE, SPEED, amplification, angular, damping, warn_resonance

CALC_ID = "mechanical/C-8101"


def _formula(v, ctx):
    omega = angular(v["speed"])
    mass = v["foundation_mass"] + v["machine_mass"] + v["soil_mass"]
    natural = math.sqrt(v["stiffness"] / mass)
    factor = amplification(omega, natural, v["damping"], CALC_ID)
    still = v["force"] / v["stiffness"]
    size = still * factor * (0.7 if v["stiffness_source"] == "calculated_ground" else 1.0)
    warn_resonance(omega / natural, ctx)
    return {
        "displacement": size * 1e6,
        "velocity": size * omega * 1e3,
        "acceleration": size * omega**2,
        "natural_frequency": natural / (2.0 * math.pi),
        "frequency_ratio": omega / natural,
        "dynamic_factor": factor,
        "static_displacement": still * 1e6,
        "mass": mass,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vertical vibration of a block foundation under a machine (GB 50040)",
        version="1.0.0",
        summary="Natural frequency and vertical vibration of a block foundation under a vertical harmonic force through its centre of gravity, to GB 50040-2020, 5.2.1.",
        keywords=(
            "压缩机基础上下振动",
            "基础上下振动",
            "block foundation",
            "vertical vibration",
            "machine foundation",
            "natural frequency",
            "resonance",
            "reciprocating machine",
            "大块式基础",
            "竖向振动",
            "强迫振动",
            "固有频率",
            "扰力",
            "动力机器基础",
            "往复式机器",
            "GB 50040",
        ),
        inputs=(
            positive("force", "Amplitude of the vertical force.", "kN", "F_vz"),
            SPEED,
            positive("stiffness", "Vertical stiffness of the ground (C-8002) or of the piles (C-8004).", "kN/m", "K_z"),
            damping("damping", "Damping ratio of the vertical vibration (C-8003).", "ζ_z"),
            positive(
                "foundation_mass", "Mass of the foundation. For piles with the mass that moves with them.", "t", "m_f"
            ),
            zero(
                "machine_mass",
                "Mass of the machine and its equipment on the foundation.",
                "t",
                "m_m",
                "the mass is included in foundation_mass",
            ),
            zero("soil_mass", "Mass of the soil on the base.", "t", "m_s", "no soil lies on the base"),
            REDUCTION,
        ),
        outputs=(
            Output("displacement", "Amplitude of the vertical displacement.", "um", "u_zz"),
            Output("velocity", "Amplitude of the velocity.", "mm/s", "v_z"),
            Output("acceleration", "Amplitude of the acceleration.", "m/s**2", "a_z"),
            Output("natural_frequency", "Natural frequency of the vertical vibration.", "Hz", "f_nz"),
            Output("frequency_ratio", "Frequency of the force over the natural frequency.", "1", "r"),
            Output("dynamic_factor", "Displacement over that of the same force at rest.", "1", "D"),
            Output("static_displacement", "Displacement if the force acted slowly.", "um", "u_st"),
            Output("mass", "Mass that vibrates.", "t", "m"),
        ),
        formulas=(
            "m = m_f + m_m + m_s",
            "ω_nz = √(K_z/m), f_nz = ω_nz/(2·π), ω = 2·π·n/60, r = ω/ω_nz",
            "D = 1/√((1 − r²)² + 4·ζ_z²·r²)",
            "u_zz = k·F_vz/K_z·D",
            "k = 0.7 for calculated_ground (3.4.11), else 1.0",
            "v_z = ω·u_zz, a_z = ω²·u_zz",
        ),
        assumptions=(
            RIGID,
            "The force passes through the centre of gravity. For an eccentric force add C-8103.",
        ),
        limitations=(
            SCOPE,
            "For several forces and orders add the displacements at the same point with C-8104.",
            "Compare the result with the limits in C-8008.",
        ),
        sources=(gb50040("5.2.1, 3.4.11", "Vertical vibration of the block and the reduction for calculated ground."),),
        related=(
            "mechanical/C-8002",
            "mechanical/C-8003",
            "mechanical/C-8103",
            "mechanical/C-8104",
        ),
        formula=_formula,
    )
)
