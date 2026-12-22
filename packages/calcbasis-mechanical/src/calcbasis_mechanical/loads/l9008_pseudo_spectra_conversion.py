"""mechanical/L-9008 — conversion between pseudo-acceleration, pseudo-velocity and displacement spectra."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._dynamics import GRAVITY, derivation, exactly_one

CALC_ID = "mechanical/L-9008"


def _formula(v, ctx):
    omega = 2.0 * math.pi / v["period"]
    given = exactly_one(v, CALC_ID, ("acceleration", "velocity", "displacement"))
    if given == "acceleration":
        displacement = v["acceleration"] / omega**2
    elif given == "velocity":
        displacement = v["velocity"] / omega
    else:
        displacement = v["displacement"] / 1000.0
    acceleration = displacement * omega**2
    return {
        "pseudo_acceleration": acceleration,
        "pseudo_velocity": displacement * omega,
        "spectral_displacement": 1000.0 * displacement,
        "acceleration_ratio": acceleration / GRAVITY,
        "angular_frequency": omega,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Conversion of spectral acceleration, velocity and displacement",
        version="1.0.0",
        summary="Pseudo-acceleration, pseudo-velocity and spectral displacement of a response spectrum from any one of them and the period: S_a = ω S_v = ω² S_d.",
        keywords=(
            "pseudo-acceleration",
            "pseudo-velocity",
            "spectral displacement",
            "response spectrum conversion",
            "tripartite plot",
            "ADRS",
            "伪加速度",
            "伪速度谱",
            "谱位移换算",
            "反应谱换算",
        ),
        inputs=(
            Param("period", "Natural period.", unit="s", symbol="T", hard_min=0.0, hard_min_exclusive=True),
            Param("acceleration", "Pseudo-acceleration.", unit="m/s^2", symbol="S_a", required=False, hard_min=0.0),
            Param("velocity", "Pseudo-velocity.", unit="m/s", symbol="S_v", required=False, hard_min=0.0),
            Param("displacement", "Spectral displacement.", unit="mm", symbol="S_d", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("spectral_displacement", "Spectral displacement.", "mm", "S_d,out"),
            Output("pseudo_velocity", "Pseudo-velocity.", "m/s", "S_v,out"),
            Output("pseudo_acceleration", "Pseudo-acceleration.", "m/s^2", "S_a,out"),
            Output("acceleration_ratio", "Pseudo-acceleration over gravity.", "1", "S_a/g"),
            Output("angular_frequency", "Angular frequency.", "rad/s", "ω"),
        ),
        formulas=(
            "ω = 2π/T",
            "S_a = ω S_v = ω² S_d",
        ),
        assumptions=(
            "Pseudo-spectral values: S_a is the acceleration that gives the peak spring force k S_d = m S_a.",
        ),
        limitations=(
            "For high damping or very long periods the true peak velocity and acceleration differ from the pseudo values.",
        ),
        sources=(
            derivation("Definition of the pseudo-spectra", "the peak spring force k S_d equals m S_a with k = m ω²."),
        ),
        related=(
            "mechanical/L-7003",
            "mechanical/L-9001",
            "mechanical/L-9010",
        ),
        formula=_formula,
    )
)
