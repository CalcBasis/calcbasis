"""mechanical/R-2903 — Curved beam on plan with fixed ends."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-2903"


def twist_factor(b, h):
    """J of a rectangle over (short side)³·(long side)"""
    short, long = min(b, h), max(b, h)
    total = sum(math.tanh(n * math.pi * long / (2.0 * short)) / n**5 for n in range(1, 40, 2))
    return (1.0 - 192.0 * short / (math.pi**5 * long) * total) / 3.0


def _formula(v, ctx):
    r, half = v["radius"], math.radians(v["angle"]) / 2.0
    b, h = v["width"], v["height"]
    bend = b * h**3 / 12.0
    twist = twist_factor(b, h) * min(b, h) ** 3 * max(b, h)
    if v["line_load"] + v["point_load"] <= 0.0:
        raise CalcError("missing_input", f"{CALC_ID}: there is no load.", hint="Give line_load, point_load or both.")
    ratio = 2.0 * (1.0 + v["poisson"]) * bend / (twist * v["torsion_share"])
    sin, cos = math.sin(half), math.cos(half)
    # work of the unit moment at mid-span against the moments of the loads and against itself
    c2, s2 = half / 2.0 + sin * cos / 2.0, half / 2.0 - sin * cos / 2.0
    own = c2 + ratio * s2
    even = (sin - c2) + ratio * (sin - half * cos - s2)
    point = sin**2 / 2.0 + ratio * (1.0 - cos - sin**2 / 2.0)
    q, p = v["line_load"], v["point_load"]
    middle = (q * r**2 * even + p * r / 2.0 * point) / own

    def bending(x):
        return middle * math.cos(x) - q * r**2 * (1.0 - math.cos(x)) - p * r / 2.0 * math.sin(x)

    def twisting(x):
        return middle * math.sin(x) - q * r**2 * (x - math.sin(x)) - p * r / 2.0 * (1.0 - math.cos(x))

    # the twisting moment is largest where the bending moment is zero, or at the end
    low, high = 0.0, half
    for _ in range(80):
        x = (low + high) / 2.0
        low, high = (x, high) if bending(x) > 0.0 else (low, x)
    zero = (low + high) / 2.0
    inner, end = twisting(zero), twisting(half)
    length = 2.0 * r * half
    return {
        "end_moment": bending(half),
        "middle_moment": middle,
        "end_torsion": abs(end),
        "largest_torsion": max(abs(inner), abs(end)),
        "zero_angle": math.degrees(zero),
        "zero_torsion": abs(inner),
        "end_shear": q * length / 2.0 + p / 2.0,
        "stiffness_ratio": ratio,
        "length": length,
        "straight_moment": -(q * length**2 / 12.0 + p * length / 8.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Curved beam on plan with fixed ends",
        version="1.0.0",
        summary="Moment, twisting moment and shear force of a concrete beam that is curved like an arc on the plan and built in at both ends, under an even load and a point load in the middle.",
        keywords=(
            "curved beam",
            "bow girder",
            "balcony beam",
            "torsion",
            "fixed ends",
            "曲线梁",
            "弧形梁",
            "弯扭耦合",
            "扭矩",
            "阳台弧梁",
        ),
        inputs=(
            positive("radius", "Radius of the axis of the beam on the plan.", "m", "R"),
            Param("angle", "Angle of the whole arc.", unit="deg", symbol="θ_0", hard_min=10.0, hard_max=180.0),
            positive("width", "Width of the section.", "mm", "b"),
            positive("height", "Depth of the section.", "mm", "h"),
            zero("line_load", "Even design load along the axis, own weight included.", "kN/m", "q", "no even load"),
            zero("point_load", "Design point load in the middle.", "kN", "P", "no point load"),
            Param(
                "torsion_share",
                "Torsion stiffness that is left over the full value. Cracks lower it far more than the bending stiffness.",
                unit="1",
                symbol="k_t",
                default=1.0,
                default_reason="the uncracked section",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "poisson",
                "Poisson ratio of concrete.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="GB/T 50010, 4.1.8",
                hard_min=0.0,
                hard_max=0.3,
            ),
        ),
        outputs=(
            Output("end_moment", "Moment at the built-in ends. Negative means tension at the top.", "kN*m", "M_e"),
            Output("middle_moment", "Moment in the middle.", "kN*m", "M_0"),
            Output("end_torsion", "Twisting moment at the ends.", "kN*m", "T_e"),
            Output("largest_torsion", "Largest twisting moment.", "kN*m", "T_max"),
            Output("zero_angle", "Angle from the middle to the point without a bending moment.", "deg", "φ_0"),
            Output("zero_torsion", "Twisting moment at that point.", "kN*m", "T_0"),
            Output("end_shear", "Shear force at the ends.", "kN", "V"),
            Output("stiffness_ratio", "Bending stiffness over torsion stiffness.", "1", "κ"),
            Output("length", "Length of the axis.", "m", "l"),
            Output("straight_moment", "End moment of a straight beam of the same length.", "kN*m", "M_s"),
        ),
        formulas=(
            "M(φ) = M_0·cos(φ) − q·R²·(1 − cos(φ)) − P·R/2·sin(φ), φ from the middle",
            "T(φ) = M_0·sin(φ) − q·R²·(φ − sin(φ)) − P·R/2·(1 − cos(φ))",
            "∫(M·cos(φ) + κ·T·sin(φ))dφ = 0 from 0 to θ_0/2 gives M_0",
            "κ = E·I/(k_t·G·J) = 2·(1 + ν)·I/(k_t·J), I = b·h³/12",
            "J = β·b_1³·h_1, β = (1 − 192·b_1/(π⁵·h_1)·Σ tanh(n·π·h_1/(2·b_1))/n⁵)/3, n = 1, 3, 5 …, b_1 the shorter side",
            "V = q·l/2 + P/2, l = R·θ_0",
            "M_s = −(q·l²/12 + P·l/8)",
        ),
        assumptions=(
            "The ends cannot turn or twist. The load acts on the axis of the beam.",
            "The beam is thin against its radius, so the theory of straight beams holds for each short piece.",
        ),
        limitations=(
            "A load beside the axis, for example from a balcony slab, adds a twisting moment along the beam. It is not covered (see R-2904 for a straight beam).",
            "The supports must take the twisting moment T_e. A column alone is often too soft for that.",
            "Design the section for M, V and T together (R-2203, R-2204).",
        ),
        sources=(statics,),
        related=(
            "mechanical/R-2904",
            "mechanical/R-2203",
            "mechanical/R-2204",
            "mechanical/R-9304",
        ),
        formula=_formula,
    )
)
