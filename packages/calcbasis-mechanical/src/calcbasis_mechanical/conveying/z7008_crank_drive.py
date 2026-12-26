"""mechanical/Z-7008 — trough driven by a crank through a spring: stroke, rod force and power."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CRANK_DRIVE, G, scope_error

CALC_ID = "mechanical/Z-7008"


def _formula(v, ctx):
    crank, rod, carry = v["crank_radius"], v["rod_stiffness"], v["trough_stiffness"]
    both = carry + rod  # N/mm
    omega = v["speed"] * math.pi / 30.0
    own = math.sqrt(1000.0 * both / v["mass"])
    ratio, damp = omega / own, v["damping"]
    real, imag = 1.0 - ratio**2, 2.0 * damp * ratio
    size = real**2 + imag**2
    if size < 1e-12:
        raise scope_error(CALC_ID, "without damping the amplitude grows without limit at resonance.", "Give a damping.")
    base = crank * rod / both
    in_phase, behind = base * real / size, base * imag / size  # parts of the motion, mm
    stretch = math.hypot(crank - in_phase, behind)
    force = rod * stretch
    amplitude = base / math.sqrt(size)
    power = omega * crank * rod * behind / 2.0 / 1e6  # kW
    out = {
        "amplitude": amplitude,
        "natural_frequency": own * 30.0 / math.pi,
        "frequency_ratio": ratio,
        "rod_force": force / 1000.0,
        "rod_stretch": stretch,
        "peak_torque": crank * (force + rod * behind) / 2.0 / 1000.0,
        "mean_power": power,
        "turnover_torque": crank**2 * carry * rod / both / 2.0 / 1000.0,
        "machine_number": amplitude / 1000.0 * omega**2 / G,
    }
    if v["efficiency"] is not None:
        out["motor_power"] = power / v["efficiency"]
    if 0.95 < ratio < 1.05:
        ctx.warn("near_resonance", "The drive runs at resonance: the stroke changes strongly with load and speed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Trough driven by a crank through a spring: stroke, rod force and power",
        version="1.0.0",
        summary="Amplitude of a trough on springs that a crank drives through an elastic connecting rod, the force in the rod, the torque at the crank while running and when it is turned over from rest, and the power.",
        keywords=(
            "eccentric drive",
            "crank drive",
            "elastic connecting rod",
            "vibrating conveyor",
            "rod force",
            "偏心连杆",
            "弹性连杆",
            "振动输送机",
            "振幅",
            "连杆力",
            "曲柄",
        ),
        inputs=(
            Param(
                "mass",
                "Vibrating mass with the share of the material that moves with it.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("crank_radius", "Radius of the crank.", unit="mm", symbol="e", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "trough_stiffness",
                "Stiffness of the springs that carry the trough, in the direction of motion.",
                unit="N/mm",
                symbol="k",
                hard_min=0.0,
            ),
            Param(
                "rod_stiffness",
                "Stiffness of the elastic rod.",
                unit="N/mm",
                symbol="k_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed of the crank.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param("damping", "Damping ratio with both springs.", symbol="ζ", hard_min=0.0, hard_max=1.0),
            Param(
                "efficiency",
                "Efficiency of the belt drive and bearings.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("amplitude", "Amplitude of the trough.", "mm", "a"),
            Output("natural_frequency", "Natural frequency with both springs.", "rpm", "n_0"),
            Output("frequency_ratio", "Working over natural frequency.", "1", "r"),
            Output("rod_force", "Peak force in the rod.", "kN", "F_d"),
            Output("rod_stretch", "Peak stretch of the rod spring.", "mm", "δ_d"),
            Output("peak_torque", "Peak torque at the crank.", "N*m", "T_max"),
            Output("mean_power", "Mean power at the crank.", "kW", "P"),
            Output("motor_power", "Power of the motor for the steady run.", "kW", "P_M"),
            Output("turnover_torque", "Peak torque to turn the crank over slowly.", "N*m", "T_0"),
            Output("machine_number", "Peak acceleration over gravity.", "1", "K"),
        ),
        formulas=(
            "n_0 = 30/π·√((k + k_d)/m), r = n/n_0",
            "a = e·k_d/(k + k_d)/√((1 − r²)² + (2·ζ·r)²)",
            "F_d = k_d·|e − a·exp(−i·ψ)|, tan ψ = 2·ζ·r/(1 − r²)",
            "P = ω·e·k_d·a·sin ψ/2, T_max = e·(F_d + k_d·a·sin ψ)/2",
            "T_0 = e²·k·k_d/(2·(k + k_d))",
        ),
        assumptions=(
            "The connecting rod is long against the crank, so that it moves the spring in a sine.",
            "Damping stands for all losses, also those of the material.",
        ),
        limitations=(
            "The base carries the reaction of the springs, which this calculation does not give.",
            "The motor must also start the machine: compare its starting torque with the torque to turn the crank over.",
        ),
        sources=(CRANK_DRIVE,),
        related=(
            "mechanical/Z-7001",
            "mechanical/Z-7002",
            "mechanical/Z-7005",
            "mechanical/Z-7009",
            "mechanical/M-8104",
        ),
        formula=_formula,
    )
)
