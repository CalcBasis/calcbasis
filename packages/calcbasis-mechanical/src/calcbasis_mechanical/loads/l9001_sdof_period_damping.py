"""mechanical/L-9001 — period, frequency and damping of a single-degree-of-freedom system."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._dynamics import GRAVITY, derivation, exactly_one

CALC_ID = "mechanical/L-9001"


def _formula(v, ctx):
    if exactly_one(v, CALC_ID, ("stiffness", "static_deflection")) == "stiffness":
        if v["mass"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: stiffness needs mass.", hint="Or give static_deflection.")
        omega = math.sqrt(v["stiffness"] / v["mass"])
    else:
        omega = math.sqrt(GRAVITY / (v["static_deflection"] / 1000.0))
    out = {
        "natural_frequency": omega / (2.0 * math.pi),
        "period": 2.0 * math.pi / omega,
        "angular_frequency": omega,
    }
    if v["mass"] is not None:
        out["critical_damping"] = 2.0 * v["mass"] * omega
    zeta = v["damping_ratio"]
    if v["damping_coefficient"] is not None:
        if zeta is not None or v["mass"] is None:
            raise CalcError(
                "conflicting_inputs" if zeta is not None else "missing_input",
                f"{CALC_ID}: damping_coefficient goes with mass and without damping_ratio.",
                hint="Give one of the two damping inputs.",
            )
        zeta = v["damping_coefficient"] / out["critical_damping"]
        if zeta >= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the damping ratio is {zeta:.3g}; the system does not oscillate.",
                hint="The results hold for damping below critical.",
            )
    if zeta is not None:
        root = math.sqrt(1.0 - zeta**2)
        out["damping_ratio_used"] = zeta
        out["damped_frequency"] = out["natural_frequency"] * root
        out["logarithmic_decrement"] = 2.0 * math.pi * zeta / root
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Natural period, frequency and damping of a single-degree-of-freedom system",
        version="1.0.0",
        summary="Natural frequency, period, critical damping, damped frequency and logarithmic decrement of a mass on a spring, from the stiffness and mass or from the deflection under its own weight.",
        keywords=(
            "natural frequency",
            "natural period",
            "single degree of freedom",
            "SDOF",
            "damping ratio",
            "logarithmic decrement",
            "critical damping",
            "单自由度",
            "自振频率",
            "对数衰减率",
            "阻尼比换算",
            "临界阻尼",
        ),
        inputs=(
            Param(
                "mass", "Vibrating mass.", unit="kg", symbol="m", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "stiffness",
                "Stiffness in the direction of vibration.",
                unit="N/m",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "static_deflection",
                "Deflection under the weight of the mass acting in the direction of vibration, instead of the stiffness.",
                unit="mm",
                symbol="δ_st",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "damping_ratio",
                "Damping as a fraction of critical.",
                symbol="ζ",
                required=False,
                hard_min=0.0,
                hard_max=0.99,
            ),
            Param(
                "damping_coefficient",
                "Viscous damping coefficient, instead of the damping ratio.",
                unit="N*s/m",
                symbol="c",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("natural_frequency", "Undamped natural frequency.", "Hz", "f_n"),
            Output("period", "Undamped natural period.", "s", "T"),
            Output("angular_frequency", "Undamped angular frequency.", "rad/s", "ω_n"),
            Output("critical_damping", "Critical damping coefficient.", "N*s/m", "c_cr"),
            Output("damping_ratio_used", "Damping ratio used.", "1", "ζ_used"),
            Output("damped_frequency", "Damped natural frequency.", "Hz", "f_d"),
            Output("logarithmic_decrement", "Logarithmic decrement of free vibration.", "1", "Λ"),
        ),
        formulas=(
            "ω_n = √(k/m) = √(g/δ_st)",
            "f_n = ω_n/(2π), T = 1/f_n",
            "c_cr = 2 m ω_n, ζ = c/c_cr",
            "f_d = f_n √(1 − ζ²), Λ = 2π ζ/√(1 − ζ²)",
        ),
        assumptions=("Linear spring, viscous damping, one direction of motion.",),
        limitations=("The spring's own mass is neglected.",),
        sources=(
            derivation(
                "Free vibration",
                "solution of m x'' + c x' + k x = 0; the ratio of successive peaks gives the logarithmic decrement.",
            ),
        ),
        related=(
            "mechanical/L-9002",
            "mechanical/L-9005",
            "mechanical/L-9003",
        ),
        formula=_formula,
    )
)
