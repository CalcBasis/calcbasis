"""mechanical/K-4012 — sag of a crane boom from its own weight."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4012"

SMALL = 0.05  # below this value of k·L the plain beam formulas are used


def _formula(v, ctx):
    length, angle = v["boom_length"], math.radians(v["angle"])
    bend = v["elastic_modulus"] * v["inertia"] * 0.01  # kN·m²
    weight = v["line_mass"] / 1000.0 * GRAVITY
    across = weight * math.cos(angle)
    push = v["axial_force"] + weight * length * math.sin(angle) / 2.0
    critical = math.pi**2 * bend / length**2
    if push >= critical:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force reaches the buckling load.",
            hint="Use a stiffer boom or less force.",
        )
    place = 0.5 * length if v["position"] is None else v["position"]
    if place > length:
        raise CalcError("invalid_value", f"{CALC_ID}: the place lies beyond the head.", hint="Lower position.")
    wave = math.sqrt(push / bend)
    turn = wave * length

    def sag(x):
        plain = across * x * (length**3 - 2.0 * length * x**2 + x**3) / (24.0 * bend)
        if turn < SMALL:
            return plain / (1.0 - push / critical)
        curve = math.tan(turn / 2.0) * math.sin(wave * x) + math.cos(wave * x) - 1.0
        return across / push * (curve / wave**2 - x * (length - x) / 2.0)

    plain = 5.0 * across * length**4 / (384.0 * bend)
    middle = sag(length / 2.0)
    if turn < SMALL:
        slope = across * length**3 / (24.0 * bend) / (1.0 - push / critical)
    else:
        slope = across / push * (math.tan(turn / 2.0) / wave - length / 2.0)
    return {
        "sag": middle * 1000.0,
        "sag_ratio": length / middle,
        "plain_sag": plain * 1000.0,
        "growth": middle / plain,
        "place_sag": sag(place) * 1000.0,
        "end_slope": slope * 1000.0,
        "axial_total": push,
        "critical_load": critical,
        "moment": across * length**2 / 8.0 + push * middle,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sag of a crane boom from its own weight",
        version="1.0.0",
        summary="Curve of a boom that bends under its own weight between foot and head, with the effect of the axial force, the slope at the ends and the bending moment at the middle.",
        keywords=(
            "boom sag own weight",
            "how much does a long lattice boom bend",
            "boom deflection between foot and head",
            "sag curve of crane boom with axial force",
            "臂架 自重 挠度",
            "臂架 自重 下垂 曲线",
            "长臂架 中部 下挠",
            "臂架 二阶 挠度 轴压力",
        ),
        inputs=(
            positive("boom_length", "Length of the boom from foot pin to head.", "m", "L"),
            Param(
                "angle",
                "Angle of the boom to the ground.",
                unit="deg",
                symbol="θ",
                required=True,
                hard_min=0.0,
                hard_max=89.0,
            ),
            positive("line_mass", "Mass of the boom for each metre.", "kg/m", "q"),
            positive(
                "inertia",
                "Second moment of area for bending in the luffing plane. For a lattice boom use the chords, lowered for the diagonals.",
                "cm**4",
                "I",
            ),
            optional_zero(
                "axial_force", "Axial force at the head from load and ropes.", "kN", "N_0", "no load and slack ropes"
            ),
            Param(
                "position",
                "Distance from the foot for the sag at one more place. Without it the middle is used.",
                unit="m",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                default=210.0,
                default_reason="structural steel",
                hard_min=1.0,
                hard_max=400.0,
            ),
        ),
        outputs=(
            Output("sag", "Sag at the middle, square to the boom.", "mm", "δ"),
            Output("sag_ratio", "Length over sag.", "1", "λ"),
            Output("plain_sag", "Sag without the effect of the axial force.", "mm", "δ_0"),
            Output("growth", "Growth of the sag by the axial force.", "1", "κ"),
            Output("place_sag", "Sag at the distance x.", "mm", "δ_x"),
            Output("end_slope", "Slope at foot and head.", "mrad", "φ"),
            Output("moment", "Bending moment at the middle.", "kN*m", "M"),
            Output("axial_total", "Axial force at the middle, with half of the own weight.", "kN", "N"),
            Output("critical_load", "Buckling load of the boom in this plane.", "kN", "N_E"),
        ),
        formulas=(
            "w = q·g·cos θ, N = N_0 + q·g·L·sin θ/2",
            "N_E = π²·E·I/L², k = √(N/(E·I))",
            "δ_x = (w/N)·{[tan(k·L/2)·sin(k·x) + cos(k·x) − 1]/k² − x·(L − x)/2}",
            "δ = δ_x at x = L/2, δ_0 = 5·w·L⁴/(384·E·I), κ = δ/δ_0, λ = L/δ",
            "φ = (w/N)·[tan(k·L/2)/k − L/2]",
            "M = w·L²/8 + N·δ",
        ),
        assumptions=(
            "Foot and head are hinges in the luffing plane.",
            "The boom has the same section and mass over its length.",
            "The own weight along the boom is replaced by its mean value over the whole length.",
        ),
        limitations=(
            "The luffing ropes pull off the axis of the boom at many cranes. That moment is not included.",
            "A lattice boom also moves by its diagonals. Lower the second moment of area for that.",
            "Sag across the luffing plane, from wind and slewing, is a different case with a free head.",
            "A boom that is lifted off the ground has a small axial force at first and grows a large one from flat ropes. Check that state too.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-4003",
            "mechanical/K-4001",
            "mechanical/K-4002",
            "mechanical/K-6304",
        ),
        formula=_formula,
    )
)
