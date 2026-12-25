"""mechanical/C-8116 — Vibration and transmitted force of a machine with rotating unbalance."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._gb import positive
from ._machine import SCOPE_FREE, amplification, angular, damping, warn_resonance

CALC_ID = "mechanical/C-8116"
_THEORY = Source(
    title="Structural dynamics: steady vibration of one mass on a spring with viscous damping under a rotating unbalance",
    publisher="Common textbook theory",
    license_status="method_cited",
    note="Derived from the equation of motion M·x″ + C·x′ + K·x = m·e·ω²·sin(ωt).",
)


def _formula(v, ctx):
    omega = angular(v["speed"])
    if v["rotor_mass"] >= v["total_mass"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: rotor_mass must be below total_mass.", hint="total_mass includes the rotor."
        )
    zeta = v["damping"]
    natural = math.sqrt(v["stiffness"] / v["total_mass"])
    r = omega / natural
    pull = v["rotor_mass"] * v["eccentricity"] / 1e6 * omega**2
    free = v["rotor_mass"] * v["eccentricity"] / v["total_mass"]
    factor = amplification(omega, natural, zeta, CALC_ID)
    pass_on = factor * math.sqrt(1.0 + (2.0 * zeta * r) ** 2)
    warn_resonance(r, ctx)
    result = {
        "displacement": free * r**2 * factor,
        "unbalance_force": pull,
        "transmitted_force": pull * pass_on,
        "transmissibility": pass_on,
        "natural_frequency": natural / (2.0 * math.pi),
        "frequency_ratio": r,
        "phase_angle": math.degrees(math.atan2(2.0 * zeta * r, 1.0 - r * r)),
        "high_speed_displacement": free,
    }
    if 0.0 < zeta < math.sqrt(0.5):
        result["peak_displacement"] = free / (2.0 * zeta * math.sqrt(1.0 - zeta**2))
        result["peak_speed"] = 60.0 * natural / math.sqrt(1.0 - 2.0 * zeta**2) / (2.0 * math.pi)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Vibration and transmitted force of a machine with rotating unbalance",
        version="1.0.0",
        summary="Vibration of a machine on springs from the unbalance of its rotor, the force it passes to the foundation, and the largest values when it runs up through resonance.",
        keywords=(
            "unbalanced rotor",
            "fan shake",
            "fan with an unbalanced rotor",
            "风机转子不平衡",
            "rotating unbalance",
            "unbalance response",
            "transmitted force",
            "transmissibility",
            "resonance",
            "run-up",
            "转子不平衡",
            "不平衡响应",
            "偏心质量",
            "传递力",
            "传递率",
            "过共振",
            "单自由度",
            "强迫振动",
            "隔振",
        ),
        inputs=(
            positive("rotor_mass", "Mass of the rotor.", "t", "m_r"),
            positive("eccentricity", "Distance of the centre of gravity of the rotor from its axis.", "um", "e"),
            Param("speed", "Speed of the rotor.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            positive("total_mass", "Mass of everything that vibrates, with the rotor.", "t", "M"),
            positive(
                "stiffness", "Stiffness of the springs or of the ground in the direction of the vibration.", "kN/m", "K"
            ),
            damping("damping", "Damping ratio.", "ζ"),
        ),
        outputs=(
            Output("displacement", "Amplitude of the vibration.", "um", "u"),
            Output("transmitted_force", "Amplitude of the force on the support.", "kN", "F_T"),
            Output("unbalance_force", "Rotating force of the unbalance.", "kN", "F_0"),
            Output("transmissibility", "Force on the support over the rotating force.", "1", "T"),
            Output("natural_frequency", "Natural frequency.", "Hz", "f_n"),
            Output("frequency_ratio", "Speed over the natural frequency.", "1", "r"),
            Output("phase_angle", "Angle by which the vibration lags behind the force.", "deg", "θ"),
            Output("high_speed_displacement", "Amplitude that the vibration tends to at high speed.", "um", "u_h"),
            Output("peak_displacement", "Largest steady amplitude at any speed.", "um", "u_p"),
            Output("peak_speed", "Speed with the largest amplitude.", "rpm", "n_p"),
        ),
        formulas=(
            "ω = 2·π·n/60, ω_n = √(K/M), f_n = ω_n/(2·π), r = ω/ω_n",
            "F_0 = m_r·e·ω²",
            "u = m_r·e/M·r²·D, D = 1/√((1 − r²)² + (2·ζ·r)²)",
            "T = D·√(1 + (2·ζ·r)²), F_T = T·F_0",
            "tan(θ) = 2·ζ·r/(1 − r²)",
            "u_h = m_r·e/M, u_p = u_h/(2·ζ·√(1 − ζ²))",
            "n_p = 60·f_n/√(1 − 2·ζ²)",
        ),
        assumptions=(
            "One mass moves in one direction on a linear spring with viscous damping.",
            "Steady state at constant speed. The support does not move.",
        ),
        limitations=(
            SCOPE_FREE,
            "A fast run through resonance stays below u_p. A slow one reaches it.",
            "For the unbalance allowed by a balance grade see M-2112.",
            "For a force that does not grow with the speed see L-9005 or C-8101.",
        ),
        sources=(_THEORY,),
        related=(
            "mechanical/C-8101",
            "mechanical/L-9005",
            "mechanical/L-9011",
            "mechanical/M-2112",
        ),
        formula=_formula,
    )
)
