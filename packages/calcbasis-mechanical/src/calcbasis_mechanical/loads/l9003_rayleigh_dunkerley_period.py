"""mechanical/L-9003 — fundamental period by the Rayleigh and Dunkerley methods."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._dynamics import derivation

CALC_ID = "mechanical/L-9003"


def _formula(v, ctx):
    if v["method"] == "rayleigh":
        rows = v["levels"]
        if not rows:
            raise CalcError("missing_input", f"{CALC_ID}: rayleigh needs levels.", hint="Mass, force, displacement.")
        kinetic = sum(r["mass"] * r["displacement"] ** 2 for r in rows)  # t·mm²
        work = sum(r["force"] * r["displacement"] for r in rows)  # kN·mm
        if kinetic <= 0.0 or work <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the forces must do positive work on the displacements.",
                hint="Use the displacements caused by the listed forces.",
            )
        period = 2.0 * math.pi * math.sqrt(kinetic / work / 1000.0)
    else:
        rows = v["parts"]
        if not rows:
            raise CalcError("missing_input", f"{CALC_ID}: dunkerley needs parts.", hint="Frequency of each part.")
        period = math.sqrt(sum(1.0 / r["frequency"] ** 2 for r in rows))
    return {"period": period, "natural_frequency": 1.0 / period}


register(
    Calculation(
        id=CALC_ID,
        name="Fundamental period by the Rayleigh or Dunkerley method",
        version="1.0.0",
        summary="Fundamental period of a building, tower or frame from the displacements under a set of lateral forces (Rayleigh), or from the frequencies of the system with one mass at a time (Dunkerley).",
        keywords=(
            "Rayleigh method",
            "Dunkerley method",
            "fundamental period",
            "natural frequency of a structure",
            "lateral displacement method",
            "瑞利法",
            "邓克利法",
            "能量法求周期",
            "基本周期估算",
            "多质点自振周期",
        ),
        inputs=(
            Param(
                "method",
                "rayleigh: from forces and displacements, gives a frequency at or above the exact one; dunkerley: from partial frequencies, at or below.",
                kind="choice",
                choices=("rayleigh", "dunkerley"),
            ),
            Param(
                "levels",
                "Levels for rayleigh.",
                kind="table",
                fields=(
                    Param("mass", "Mass of the level.", unit="t", hard_min=0.0),
                    Param("force", "Lateral force at the level, for example the weight.", unit="kN", hard_min=0.0),
                    Param(
                        "displacement",
                        "Displacement of the level under all the forces together.",
                        unit="mm",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=100,
                required=False,
            ),
            Param(
                "parts",
                "Partial systems for dunkerley.",
                kind="table",
                fields=(
                    Param(
                        "frequency",
                        "Frequency with only this mass present.",
                        unit="Hz",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=100,
                required=False,
            ),
        ),
        outputs=(
            Output("period", "Fundamental period.", "s", "T_1"),
            Output("natural_frequency", "Fundamental frequency.", "Hz", "f_1"),
        ),
        formulas=(
            "Rayleigh: T_1 = 2π √(Σ m_i d_i²/Σ F_i d_i)",
            "Dunkerley: 1/f_1² = Σ 1/f_i²",
        ),
        assumptions=("Linear elastic structure without damping.",),
        limitations=(
            "The Rayleigh result is close when the forces resemble the inertia forces of the first mode; forces equal to the weights are the usual choice.",
            "Dunkerley needs well separated higher modes; it underestimates the frequency.",
        ),
        sources=(
            derivation(
                "Energy method and trace of the flexibility matrix",
                "equal maximum kinetic and strain energy for the assumed shape; the sum of 1/ω² of all modes equals the sum of m_i f_ii, so dropping the higher modes gives a lower bound.",
            ),
        ),
        related=(
            "mechanical/L-7103",
            "mechanical/L-4204",
            "mechanical/L-9002",
            "mechanical/G-8101",
        ),
        formula=_formula,
    )
)
