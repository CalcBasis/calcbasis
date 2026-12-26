"""mechanical/Z-7013 — bending of a vibrating trough between its supports."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHAKEN_BEAM, G, scope_error

CALC_ID = "mechanical/Z-7013"


def _formula(v, ctx):
    span, mass, omega = v["span"], v["line_mass"], v["speed"] * math.pi / 30.0
    stiff, module = v["modulus"] * v["moment_of_inertia"] * 10.0, v["section_modulus"] * 1e-6  # N·m², m³
    own = (math.pi / span) ** 2 * math.sqrt(stiff / mass)
    ratio = omega / own
    if ratio >= 0.999:
        raise scope_error(
            CALC_ID,
            "the trough works at or above its own bending frequency.",
            "Stiffen it or bring the supports closer.",
        )
    half, move = math.pi * math.sqrt(ratio) / 2.0, v["amplitude"] / 1000.0
    up, down = 1.0 / math.cos(half), 1.0 / math.cosh(half)
    rigid = mass * omega**2 * move * span**2 / 8.0
    if half < 0.05:
        moment = rigid  # both terms cancel; the next term is below 1e-6
    else:
        moment = stiff * (2.0 * half / span) ** 2 * move / 2.0 * (up - down)
    out = {
        "bending_frequency": own * 30.0 / math.pi,
        "frequency_ratio": ratio,
        "middle_amplitude": 1000.0 * move * (up + down) / 2.0,
        "dynamic_moment": moment / 1000.0,
        "stress_amplitude": moment / module / 1e6,
        "mean_stress": mass * G * span**2 / 8.0 / module / 1e6,
        "rigid_stress": rigid / module / 1e6,
        "magnification": moment / rigid,
    }
    if ratio > 0.7:
        ctx.warn(
            "too_soft",
            "The working speed is close to the bending frequency: the middle swings much more than the ends.",
        )
    if v["allowed_range"] is not None:
        out["utilization"] = out["stress_amplitude"] / v["allowed_range"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overstressed", "The amplitude of the stress is above the allowed one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending of a vibrating trough between its supports",
        version="1.0.0",
        summary="Stress in a vibrating trough as a beam between two supports from weight and inertia, the larger amplitude in its middle, and the distance of its own bending frequency from the working speed.",
        keywords=(
            "trough bending",
            "dynamic stress",
            "bending frequency",
            "vibrating conveyor frame",
            "fatigue",
            "振动槽体",
            "动弯曲",
            "弯曲固有频率",
            "疲劳",
            "槽体开裂",
        ),
        inputs=(
            Param(
                "span", "Distance between the supports.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "line_mass",
                "Mass per length of trough and material that moves with it.",
                unit="kg/m",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment_of_inertia",
                "Second moment of area of the trough.",
                unit="cm**4",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "section_modulus",
                "Section modulus of the trough.",
                unit="cm**3",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "amplitude",
                "Amplitude of the supports, square to the trough.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Working speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_range",
                "Allowed amplitude of stress, for example of its welds.",
                unit="MPa",
                symbol="σ_A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bending_frequency", "Lowest bending frequency of the trough.", "rpm", "n_1"),
            Output("frequency_ratio", "Working speed over this frequency.", "1", "r"),
            Output("middle_amplitude", "Amplitude in the middle.", "mm", "a_m"),
            Output("dynamic_moment", "Amplitude of the bending moment in the middle.", "kN*m", "M_d"),
            Output("stress_amplitude", "Amplitude of the bending stress.", "MPa", "σ_a"),
            Output("mean_stress", "Stress from weight alone.", "MPa", "σ_m"),
            Output("rigid_stress", "Amplitude of the stress if the trough were rigid.", "MPa", "σ_0"),
            Output("magnification", "Amplitude of the stress over that of a rigid trough.", "1", "V"),
            Output("utilization", "Amplitude of the stress over the allowed one.", "1", "u"),
        ),
        formulas=(
            "n_1 = 30·π/L²·√(E·I/q), r = n/n_1, λ = π·√r/L",
            "a_m = a/2·(1/cos(λ·L/2) + 1/cosh(λ·L/2))",
            "M_d = E·I·λ²·a/2·(1/cos(λ·L/2) − 1/cosh(λ·L/2))",
            "σ_a = M_d/W, σ_m = q·g·L²/(8·W), σ_0 = q·ω²·a·L²/(8·W)",
        ),
        assumptions=(
            "The trough is an even beam that is hinged on two supports which move together.",
            "Damping is left out, which matters only close to the bending frequency.",
        ),
        limitations=(
            "Troughs on many springs or with overhanging ends bend differently: use a model with all supports.",
            "Local bending of thin side walls and the welds at the drive bracket often crack first and are not covered.",
        ),
        sources=(SHAKEN_BEAM,),
        related=(
            "mechanical/Z-7001",
            "mechanical/Z-7005",
            "mechanical/Z-7007",
        ),
        formula=_formula,
    )
)
