"""mechanical/K-4003 — boom in the luffing plane under axial force and own weight."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import GRAVITY, positive

CALC_ID = "mechanical/K-4003"


def _formula(v, ctx):
    length, axial = v["boom_length"], v["axial_force"]
    line = v["mass_per_length"] * GRAVITY / 1000.0 * math.cos(math.radians(v["boom_angle"]))
    head = v["head_moment"]
    stiff = v["elastic_modulus"] * v["inertia"] * 1e-2  # kN·m²
    critical = math.pi**2 * stiff / length**2
    if axial >= critical:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the axial force is above the critical force of {critical:.4g} kN.",
            hint="The boom buckles in the luffing plane. Use a stiffer section or a midfall rope.",
        )

    def flat(x):
        return line * x * (length - x) / 2.0 + head * x / length

    spot = min(max(length / 2.0 + head / (line * length), 0.0), length) if line > 0.0 else length
    first = max((flat(spot), flat(length)), key=abs)
    wave = math.sqrt(axial / stiff)
    lift = line / wave**2
    sine = (head + lift * (1.0 - math.cos(wave * length))) / math.sin(wave * length)

    def bent(x):
        return lift * math.cos(wave * x) + sine * math.sin(wave * x) - lift

    places = [length]
    if lift != 0.0 or sine != 0.0:
        top = math.atan2(sine, lift) / wave
        places += [x for x in (top, top + math.pi / wave) if 0.0 < x < length]
    place = max(places, key=lambda x: abs(bent(x)))
    second = bent(place)
    middle = length / 2.0
    result = {
        "critical_force": critical,
        "safety": critical / axial,
        "cross_load": line,
        "first_moment": first,
        "largest_moment": second,
        "moment_place": place,
        "deflection": (bent(middle) - flat(middle)) / axial * 1000.0,
    }
    if first != 0.0:
        result["growth"] = abs(second / first)
    if v["chord_distance"] is not None:
        pair = abs(second) / (v["chord_distance"] / 1000.0)
        result["chord_push"] = (axial / 2.0 + pair) / v["chords_per_side"]
        result["chord_pull"] = (pair - axial / 2.0) / v["chords_per_side"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crane boom in the luffing plane: moment with axial force",
        version="1.0.0",
        summary="Largest moment of a crane boom that is held at foot and head, from its own weight and a head moment, with the growth by the axial force, and the chord forces.",
        keywords=(
            "crane boom beam column",
            "boom own weight axial force moment",
            "luffing plane boom stability",
            "boom chord force",
            "起重臂 变幅平面 稳定",
            "桁架臂 自重 弯矩 放大",
            "起重臂 弦杆力 压弯",
        ),
        inputs=(
            positive("boom_length", "Length of the boom from foot to head.", "m", "L"),
            Param(
                "boom_angle",
                "Angle of the boom above the horizontal.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=90.0,
            ),
            positive("axial_force", "Mean axial force in the boom.", "kN", "N"),
            Param("mass_per_length", "Mass of the boom per length.", unit="kg/m", symbol="m", hard_min=0.0),
            Param(
                "head_moment",
                "Moment at the head from ropes that pass beside the axis. Positive: it bends the boom down, like its weight.",
                unit="kN*m",
                symbol="M_h",
                default=0.0,
                default_reason="all ropes meet on the axis",
            ),
            positive("inertia", "Second moment of area in the luffing plane, reduced for soft lacing.", "cm**4", "I"),
            positive("elastic_modulus", "Elastic modulus of the steel.", "GPa", "E"),
            positive(
                "chord_distance",
                "Distance between top and bottom chords, for the chord forces.",
                "mm",
                "h",
                required=False,
            ),
            Param(
                "chords_per_side",
                "Chords at the top, and the same number at the bottom.",
                symbol="n",
                default=2.0,
                default_reason="four chords in all",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("critical_force", "Critical force for elastic buckling.", "kN", "N_cr"),
            Output("safety", "Critical force over axial force.", "1", "ν"),
            Output("cross_load", "Part of the weight that bends the boom.", "kN/m", "q"),
            Output("first_moment", "Largest moment without the axial force.", "kN*m", "M_1"),
            Output("largest_moment", "Largest moment with the axial force.", "kN*m", "M_2"),
            Output("moment_place", "Its place from the foot.", "m", "x_M"),
            Output("growth", "Growth of the moment.", "1", "k_M"),
            Output("deflection", "Deflection at the middle of the boom.", "mm", "f"),
            Output("chord_push", "Largest compression in one chord.", "kN", "F_c"),
            Output("chord_pull", "Tension in the opposite chord. Negative: it still presses.", "kN", "F_t"),
        ),
        formulas=(
            "q = m·g·cos θ, N_cr = π²·E·I/L², k = √(N/(E·I))",
            "M_1 = max of q·x·(L − x)/2 + M_h·x/L",
            "M(x) = q/k²·(cos kx − 1) + D·sin kx",
            "D = [M_h + q/k²·(1 − cos kL)]/sin kL, M_2 = max |M(x)|",
            "f = [M(L/2) − q·L²/8 − M_h/2]/N",
            "F_c = (N/2 + |M_2|/h)/n, F_t = (|M_2|/h − N/2)/n",
        ),
        assumptions=(
            "The boom can turn at its foot and at its head, and the luffing ropes hold the head in this plane.",
            "The section and the axial force are the same over the whole length.",
        ),
        limitations=(
            "Sideways the boom is much softer. See the page for sideways buckling.",
            "Factors for hoisting and safety must be in the loads, because the moment grows faster than the force.",
            "A midfall rope or a boom without straight axis changes the moments.",
        ),
        sources=(
            Source(
                title="Bending of a pinned beam with axial force",
                license_status="own_derivation",
                note="Exact solution of the bending equation with even load and one end moment, derived for this page.",
            ),
        ),
        related=("mechanical/K-4001", "mechanical/K-4002", "mechanical/K-4004", "mechanical/K-2407"),
        formula=_formula,
    )
)
