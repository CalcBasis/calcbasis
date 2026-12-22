"""mechanical/F-8303 — natural frequency of a hydraulic motor with an inertia."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS, displacement
from ._dynamics import HAWE_FREQUENCY, UFL_SERVO, volume
from ._oil import oil_modulus, positive

CALC_ID = "mechanical/F-8303"


def _formula(v, ctx):
    ratio = v["gear_ratio"]
    inertia = v["motor_inertia"] + v["load_inertia"] / ratio**2
    per_radian = v["displacement"] * 1e-6 / (2.0 * math.pi)
    stiffness = 2.0 * v["bulk_modulus"] * 1e6 * per_radian**2 / (v["side_volume"] / 1e3)
    omega = math.sqrt(stiffness / inertia)
    return {
        "natural_frequency": omega / (2.0 * math.pi),
        "angular_frequency": omega,
        "torsional_stiffness": stiffness,
        "total_inertia": inertia,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Natural frequency of a hydraulic motor drive",
        version="1.0.0",
        summary=(
            "Torsional stiffness of the oil on both sides of a hydraulic motor closed off by its valve, and the natural "
            "frequency with the inertia it turns, with or without a gearbox: ω = √(2·K·(V_g/2π)²/(V_0·J))."
        ),
        keywords=(
            "hydraulic motor natural frequency",
            "torsional stiffness",
            "oil spring",
            "rotary drive",
            "load inertia",
            "gearbox",
            "servo motor hydraulic",
            "resonance",
            "马达固有频率",
            "液压马达",
            "转动惯量",
            "扭转刚度",
            "液压弹簧",
        ),
        inputs=(
            displacement("motor"),
            volume(
                "side_volume",
                "Oil volume of one side between valve and motor: line, dead volume of the ports and half the "
                "displacement. Both sides alike.",
                "V_0",
            ),
            oil_modulus(
                "Effective bulk modulus of the oil with air and container; 1400 MPa is a common value for design."
            ),
            positive("load_inertia", "Mass moment of inertia of the load at its own shaft.", "kg*m**2", "J_L"),
            positive(
                "gear_ratio",
                "Turns of the motor for one turn of the load.",
                "1",
                "i",
                required=False,
                default=1.0,
                default_reason="motor directly on the load",
            ),
            Param(
                "motor_inertia",
                "Inertia of the motor and of the parts on its shaft.",
                unit="kg*m**2",
                symbol="J_m",
                required=False,
                default=0.0,
                default_reason="small against the load",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("natural_frequency", "Natural frequency of the drive.", "Hz", "f"),
            Output("angular_frequency", "Natural angular frequency.", "rad/s", "ω"),
            Output("torsional_stiffness", "Stiffness of the oil at the motor shaft.", "N*m/rad", "c_t"),
            Output("total_inertia", "Inertia at the motor shaft.", "kg*m**2", "J"),
        ),
        formulas=(
            "J = J_m + J_L/i²",
            "c_t = 2·K·(V_g/(2π))²/V_0",
            "ω = √(c_t/J), f = ω/(2π)",
        ),
        assumptions=(
            "The valve closes both sides without leakage. Shafts, couplings and gears are rigid and without play.",
        ),
        limitations=(
            "In a closed circuit with a pump only the high-pressure side acts as a spring, because the feed pump holds "
            "the low pressure: the stiffness is then half and the frequency 0.71 times as high.",
            "Leakage of the motor adds damping, which is not calculated.",
        ),
        sources=(MECHANICS, HAWE_FREQUENCY, UFL_SERVO),
        related=("mechanical/F-8301", "mechanical/F-2204", "mechanical/F-2301"),
        formula=_formula,
    )
)
