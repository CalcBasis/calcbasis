"""mechanical/Z-7007 — stroke and foundation force of an unbalance driven trough."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import UNBALANCE, G, one_of, scope_error

CALC_ID = "mechanical/Z-7007"


def _formula(v, ctx):
    mass, stiffness, turning = v["mass"], 1000.0 * v["stiffness"], math.pi * v["frequency"] / 30.0
    natural = math.sqrt(stiffness / mass)
    ratio, loss = turning / natural, 2.0 * v["damping"] * turning / natural
    size = math.hypot(1.0 - ratio**2, loss)
    if size < 1e-6:
        raise scope_error(
            CALC_ID, "without damping the stroke grows without limit at resonance.", "Change the springs."
        )
    gain = ratio**2 / size / mass
    if one_of(CALC_ID, v, ("unbalance", "wanted_amplitude")) == "unbalance":
        unbalance = v["unbalance"]
    else:
        unbalance = v["wanted_amplitude"] / 1000.0 / gain
    stroke, force = unbalance * gain, unbalance * turning**2
    passed = stiffness * stroke * math.hypot(1.0, loss)
    if ratio < math.sqrt(2.0):
        ctx.warn("not_isolated", "The springs are too stiff: the foundation gets more than the exciting force.")
    return {
        "used_unbalance": unbalance,
        "exciting_force": force / 1000.0,
        "amplitude": 1000.0 * stroke,
        "natural_frequency": 30.0 / math.pi * natural,
        "frequency_ratio": ratio,
        "machine_number": stroke * turning**2 / G,
        "foundation_force": passed / 1000.0,
        "transmitted_share": passed / force,
        "static_deflection": 1000.0 * mass * G / stiffness,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stroke and foundation force of an unbalance driven trough",
        version="1.0.0",
        summary="Exciting force, amplitude, natural frequency and force on the foundation of a trough on soft springs that is shaken by unbalanced weights, or the unbalance for a wanted amplitude.",
        keywords=(
            "unbalance motor",
            "vibrator motor",
            "eccentric weight",
            "exciting force",
            "force on foundation",
            "惯性激振",
            "偏心块",
            "振动电机",
            "激振力",
            "动载荷",
        ),
        inputs=(
            Param(
                "mass",
                "Vibrating mass with vibrators and the share of the material that moves with it.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unbalance",
                "Unbalance of all weights: mass times eccentricity. Give this or the amplitude.",
                unit="kg*m",
                symbol="U",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_amplitude",
                "Amplitude wanted.",
                unit="mm",
                symbol="a_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("frequency", "Working speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "stiffness",
                "Stiffness of all springs in the direction of motion.",
                unit="N/mm",
                symbol="k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "damping",
                "Damping ratio of the springs.",
                symbol="ζ",
                required=False,
                default=0.0,
                default_reason="no damping",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("used_unbalance", "Unbalance.", "kg*m", "U_u"),
            Output("exciting_force", "Peak force of the weights.", "kN", "F_0"),
            Output("amplitude", "Amplitude of the trough.", "mm", "a"),
            Output("natural_frequency", "Natural frequency.", "rpm", "n_0"),
            Output("frequency_ratio", "Working over natural frequency.", "1", "r"),
            Output("machine_number", "Peak acceleration over gravity.", "1", "K"),
            Output("foundation_force", "Peak dynamic force on the foundation.", "kN", "F_t"),
            Output("transmitted_share", "Foundation force over exciting force.", "1", "T"),
            Output(
                "static_deflection",
                "Deflection of the springs under the weight, if they have this stiffness upright.",
                "mm",
                "s_0",
            ),
        ),
        formulas=(
            "ω = π·n/30, n_0 = 30/π·√(k/m), r = n/n_0, F_0 = U·ω²",
            "a = U/m·r²/√((1 − r²)² + (2·ζ·r)²)",
            "F_t = k·a·√(1 + (2·ζ·r)²), T = F_t/F_0, K = a·ω²/g, s_0 = m·g/k",
        ),
        assumptions=(
            "The trough moves as one rigid mass along one line through its centre of gravity.",
            "Two vibrators run against each other and their forces add up along this line.",
        ),
        limitations=(
            "While it runs up and down the machine passes the natural frequency and shakes more for a moment.",
            "The force on the foundation acts along the line of motion: split it into its level and upright parts.",
            "Data sheets give the force of a vibrator motor at its own speed, sometimes for one side only.",
        ),
        sources=(UNBALANCE,),
        related=(
            "mechanical/Z-7001",
            "mechanical/Z-7002",
            "mechanical/M-5604",
        ),
        formula=_formula,
    )
)
